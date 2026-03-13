# Advanced AI Conversational Chatbot

A modern, full-featured AI chatbot application with authentication, canvas-based code editing, image generation, and multi-modal conversation capabilities.

## Features

### 🤖 AI Capabilities
- **Multi-modal Conversations**: Text-only and image-based chats
- **Code Generation & Editing**: Interactive canvas for code visualization and editing
- **Image Generation**: AI-powered image creation using Stability AI
- **Vision Analysis**: Detailed image analysis and description

### 🎨 User Interface
- **Modern Design**: Clean, responsive UI inspired by OpenAI's interface
- **Dark/Light Mode**: Toggle between themes
- **Real-time Updates**: Live typing indicators and message streaming
- **Mobile Responsive**: Optimized for all device sizes

### 🔐 Authentication System
- **User Registration**: Secure account creation
- **Login/Logout**: Session management
- **Password Security**: Bcrypt hashing
- **Protected Routes**: Authenticated access control

### 💻 Code Canvas
- **Syntax Highlighting**: Multi-language code support
- **Interactive Editing**: Real-time code modification
- **Export Options**: Save and download generated code
- **Multiple Languages**: Python, JavaScript, HTML, CSS, and more

### 🖼️ Image Features
- **Upload & Analysis**: Drag-and-drop image analysis
- **Generate Images**: AI-powered image creation
- **Image Gallery**: View conversation image history
- **Multiple Formats**: Support for various image formats

## Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd advanced-ai-chatbot
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**
Create a `.env` file in the root directory:
```env
SECRET_KEY=your_secret_key_here
GOOGLE_API_KEY=your_google_api_key
STABILITY_API_KEY=your_stability_api_key
DATABASE_URL=sqlite:///chatbot.db
```

5. **Initialize database**
```bash
python app.py init-db
```

6. **Run the application**
```bash
python app.py
```

The application will be available at `http://localhost:5000`

## API Keys Setup

### Google Gemini API
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Add it to your `.env` file as `GOOGLE_API_KEY`

### Stability AI API (for image generation)
1. Sign up at [Stability AI](https://beta.dreamstudio.ai/)
2. Generate an API key
3. Add it to your `.env` file as `STABILITY_API_KEY`

## Usage

### Authentication
- Register a new account or login with existing credentials
- All conversations are tied to user accounts
- Secure session management

### Text Conversations
- Start chatting without any image requirements
- AI responds to general questions and requests
- Context-aware conversation flow

### Image Analysis
- Upload images via drag-and-drop or file picker
- Ask questions about uploaded images
- Get detailed visual analysis and descriptions

### Code Generation
- Request code in any programming language
- View code in interactive canvas
- Edit and modify generated code
- Export code to files

### Image Generation
- Describe what you want to create
- AI generates images based on descriptions
- View and download generated images

## Project Structure

```
advanced-ai-chatbot/
├── app.py              # Main Flask application
├── models.py           # Database models
├── auth.py             # Authentication routes
├── api.py              # API endpoints
├── config.py           # Configuration settings
├── requirements.txt    # Python dependencies
├── .env               # Environment variables (create this)
├── static/
│   ├── css/
│   │   └── style.css  # Styles
│   ├── js/
│   │   ├── main.js    # Main JavaScript
│   │   ├── canvas.js  # Code canvas functionality
│   │   └── image.js   # Image handling
│   └── images/        # Static images
└── templates/
    ├── base.html      # Base template
    ├── index.html     # Main chat interface
    ├── login.html     # Login page
    └── register.html  # Registration page
```

## Technologies Used

- **Backend**: Flask, SQLAlchemy, Flask-Login
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **AI APIs**: Google Gemini, Stability AI
- **Database**: SQLite (development), PostgreSQL (production)
- **Authentication**: Flask-Login, Bcrypt
- **Styling**: Modern CSS with custom components

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Create an issue on GitHub
- Check the documentation
- Review the FAQ section

## Changelog

### v1.0.0
- Initial release
- Multi-modal AI conversations
- Authentication system
- Code canvas functionality
- Image generation capabilities
- Modern responsive UI
