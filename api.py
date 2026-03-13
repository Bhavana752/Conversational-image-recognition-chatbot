import os
import base64
import json
import io
from datetime import datetime
from flask import Blueprint, request, jsonify, current_app
from flask_login import login_required, current_user
from PIL import Image
import google.generativeai as genai
import requests
from models import db, Conversation, Message, GeneratedImage

api_bp = Blueprint('api', __name__)

@api_bp.route('/chat', methods=['POST'])
@login_required
def chat():
    try:
        data = request.get_json()
        message = data.get('message')
        image_data = data.get('image')
        conversation_id = data.get('conversation_id')
        
        if not message:
            return jsonify({'success': False, 'error': 'Message is required'})
        
        if not conversation_id:
            conversation = Conversation(user_id=current_user.id, title=message[:50])
            db.session.add(conversation)
            db.session.flush()
            conversation_id = conversation.id
        else:
            conversation = Conversation.query.filter_by(id=conversation_id, user_id=current_user.id).first()
            if not conversation:
                return jsonify({'success': False, 'error': 'Conversation not found'})
        
        user_message = Message(
            conversation_id=conversation_id,
            role='user',
            content=message
        )
        
        if image_data:
            image_path = save_uploaded_image(image_data)
            user_message.image_path = image_path
        
        db.session.add(user_message)
        
        try:
            genai.configure(api_key=current_app.config['GOOGLE_API_KEY'])
            model = genai.GenerativeModel('gemini-2.0-flash-exp')
            
            system_prompt = """You are an advanced AI assistant. You can help with various tasks including:
            - General conversations and questions
            - Code generation and programming help
            - Image analysis and description
            - Creative writing and content creation
            - Problem solving and explanations
            
            Be helpful, accurate, and conversational. When generating code, format it properly and explain what it does.
            
            IMPORTANT: Maintain conversation context and refer to previous messages when relevant. If the user asks follow-up questions, consider the entire conversation history."""
            
            # Build conversation context
            conversation_context = []
            if conversation_id:
                try:
                    # Get recent conversation history (last 10 messages to avoid token limits)
                    recent_messages = Message.query.filter_by(conversation_id=conversation_id)\
                        .order_by(Message.timestamp.desc())\
                        .limit(10)\
                        .all()
                    
                    # Reverse to chronological order
                    recent_messages.reverse()
                    
                    for msg in recent_messages:
                        role = "User" if msg.role == "user" else "Assistant"
                        conversation_context.append(f"{role}: {msg.content}")
                except Exception as e:
                    print(f"Error loading conversation context: {e}")
                    conversation_context = []
            
            # Build the full prompt with context
            context_text = "\n".join(conversation_context) if conversation_context else ""
            full_prompt = f"{system_prompt}\n\nConversation History:\n{context_text}\n\nCurrent User Message: {message}"
            
            if image_data:
                image_bytes = base64.b64decode(image_data.split(',')[1])
                image = Image.open(io.BytesIO(image_bytes))
                if image.mode != 'RGB':
                    image = image.convert('RGB')
                
                response = model.generate_content([full_prompt, image])
            else:
                response = model.generate_content(full_prompt)
            
            ai_response = response.text
            
            ai_message = Message(
                conversation_id=conversation_id,
                role='assistant',
                content=ai_response
            )
            
            if 'code' in message.lower() or '```' in ai_response:
                code_content, code_language = extract_code_from_response(ai_response)
                if code_content:
                    ai_message.code_content = code_content
                    ai_message.code_language = code_language
            
            db.session.add(ai_message)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'response': ai_response,
                'conversation_id': conversation_id,
                'has_code': bool(ai_message.code_content)
            })
            
        except Exception as e:
            return jsonify({'success': False, 'error': f'AI processing error: {str(e)}'})
    
    except Exception as e:
        return jsonify({'success': False, 'error': f'Server error: {str(e)}'})

@api_bp.route('/generate-image', methods=['POST'])
@login_required
def generate_image():
    try:
        data = request.get_json()
        prompt = data.get('prompt')
        
        if not prompt:
            return jsonify({'success': False, 'error': 'Prompt is required'})
        
        stability_api_key = current_app.config['STABILITY_API_KEY']
        if not stability_api_key:
            return jsonify({'success': False, 'error': 'Image generation not configured'})
        
        response = requests.post(
            "https://api.stability.ai/v1/generation/stable-diffusion-xl-1024-v1-0/text-to-image",
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
                "Authorization": f"Bearer {stability_api_key}"
            },
            json={
                "text_prompts": [{"text": prompt}],
                "cfg_scale": 7,
                "height": 1024,
                "width": 1024,
                "steps": 20,
                "samples": 1,
            },
        )
        
        if response.status_code != 200:
            return jsonify({'success': False, 'error': 'Image generation failed'})
        
        data = response.json()
        image_data = data["artifacts"][0]["base64"]
        
        image_path = save_generated_image(image_data)
        
        generated_image = GeneratedImage(
            user_id=current_user.id,
            prompt=prompt,
            image_path=image_path
        )
        db.session.add(generated_image)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'image_url': f'/static/{image_path}',
            'prompt': prompt
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': f'Image generation error: {str(e)}'})

@api_bp.route('/conversations')
@login_required
def get_conversations():
    conversations = Conversation.query.filter_by(user_id=current_user.id).order_by(Conversation.updated_at.desc()).all()
    return jsonify({
        'success': True,
        'conversations': [{
            'id': conv.id,
            'title': conv.title,
            'created_at': conv.created_at.isoformat(),
            'updated_at': conv.updated_at.isoformat()
        } for conv in conversations]
    })

@api_bp.route('/conversation/<int:conversation_id>')
@login_required
def get_conversation(conversation_id):
    conversation = Conversation.query.filter_by(id=conversation_id, user_id=current_user.id).first()
    if not conversation:
        return jsonify({'success': False, 'error': 'Conversation not found'})
    
    messages = Message.query.filter_by(conversation_id=conversation_id).order_by(Message.timestamp.asc()).all()
    return jsonify({
        'success': True,
        'conversation': {
            'id': conversation.id,
            'title': conversation.title,
            'messages': [{
                'id': msg.id,
                'role': msg.role,
                'content': msg.content,
                'image_path': msg.image_path,
                'code_content': msg.code_content,
                'code_language': msg.code_language,
                'timestamp': msg.timestamp.isoformat()
            } for msg in messages]
        }
    })

def save_uploaded_image(image_data):
    if ',' in image_data:
        image_data = image_data.split(',')[1]
    
    image_bytes = base64.b64decode(image_data)
    image = Image.open(io.BytesIO(image_bytes))
    
    if image.mode != 'RGB':
        image = image.convert('RGB')
    
    filename = f"upload_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
    upload_dir = os.path.join('static', 'uploads')
    os.makedirs(upload_dir, exist_ok=True)
    
    filepath = os.path.join(upload_dir, filename)
    image.save(filepath, 'JPEG', quality=85)
    
    return f"uploads/{filename}"

def save_generated_image(image_data):
    image_bytes = base64.b64decode(image_data)
    filename = f"generated_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    
    upload_dir = os.path.join('static', 'generated')
    os.makedirs(upload_dir, exist_ok=True)
    
    filepath = os.path.join(upload_dir, filename)
    with open(filepath, 'wb') as f:
        f.write(image_bytes)
    
    return f"generated/{filename}"

def extract_code_from_response(response):
    if '```' in response:
        lines = response.split('\n')
        code_lines = []
        language = 'text'
        in_code_block = False
        
        for line in lines:
            if line.strip().startswith('```'):
                if not in_code_block:
                    in_code_block = True
                    lang = line.strip()[3:].strip()
                    if lang:
                        language = lang
                else:
                    break
            elif in_code_block:
                code_lines.append(line)
        
        if code_lines:
            return '\n'.join(code_lines), language
    
    return None, None
