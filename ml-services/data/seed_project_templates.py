"""
Seed script for project templates - 50+ curated project ideas across domains.
Follows the pattern from seed_learning_resources.py and seed_interview_questions.py.
"""

import asyncio
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'backend'))

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from models.project_template import ProjectTemplate
from config import settings
import uuid


# Define 50+ project templates across domains
PROJECT_TEMPLATES = [
    # Web Development - Beginner (5)
    {
        'title': 'Todo List Application',
        'description': 'Build a fully functional todo list app with CRUD operations, local storage persistence, and filtering capabilities. Perfect first project for learning JavaScript and DOM manipulation.',
        'domain': 'web_development',
        'difficulty': 'beginner',
        'skills_required': ['HTML', 'CSS', 'JavaScript'],
        'skills_learned': ['DOM Manipulation', 'Local Storage', 'Event Handling', 'JavaScript ES6'],
        'estimated_hours': 20,
        'learning_outcomes': ['Build interactive UI', 'Manage state in frontend', 'Handle user input and validation', 'Persist data in browser'],
        'example_features': ['Add/delete tasks', 'Mark tasks complete', 'Filter by status', 'Edit task names', 'Persist data'],
        'tech_stack': ['HTML5', 'CSS3', 'Vanilla JavaScript'],
        'prerequisites': [],
        'difficulty_level': 1,
        'resource_links': ['https://developer.mozilla.org/en-US/docs/Web/API/Window/localStorage', 'https://javascript.info/dom-nodes'],
        'github_examples': ['https://github.com/tastejs/todomvc']
    },
    {
        'title': 'Weather Dashboard',
        'description': 'Create a weather application that fetches real-time weather data from OpenWeatherMap API and displays current conditions, 5-day forecast, and weather alerts.',
        'domain': 'web_development',
        'difficulty': 'beginner',
        'skills_required': ['HTML', 'CSS', 'JavaScript'],
        'skills_learned': ['API Integration', 'Fetch API', 'Async/Await', 'JSON Parsing'],
        'estimated_hours': 15,
        'learning_outcomes': ['Work with REST APIs', 'Handle asynchronous operations', 'Display dynamic data', 'Error handling'],
        'example_features': ['Current weather display', '5-day forecast', 'City search', 'Weather icons', 'Temperature units toggle'],
        'tech_stack': ['HTML', 'CSS', 'JavaScript', 'OpenWeatherMap API'],
        'prerequisites': [],
        'difficulty_level': 1,
        'resource_links': ['https://openweathermap.org/api', 'https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API'],
        'github_examples': []
    },
    {
        'title': 'Portfolio Website',
        'description': 'Design and build a professional portfolio website showcasing your projects, skills, and resume. Includes responsive design and contact form.',
        'domain': 'web_development',
        'difficulty': 'beginner',
        'skills_required': ['HTML', 'CSS'],
        'skills_learned': ['Responsive Design', 'CSS Grid', 'Flexbox', 'Web Design Principles'],
        'estimated_hours': 18,
        'learning_outcomes': ['Create responsive layouts', 'Design professional UI', 'Implement navigation', 'Optimize for mobile'],
        'example_features': ['Hero section', 'Project showcase', 'Skills section', 'Contact form', 'Responsive navigation'],
        'tech_stack': ['HTML5', 'CSS3', 'JavaScript (optional)'],
        'prerequisites': [],
        'difficulty_level': 1,
        'resource_links': ['https://css-tricks.com/snippets/css/a-guide-to-flexbox/'],
        'github_examples': []
    },
    {
        'title': 'Calculator App',
        'description': 'Build a functional calculator with basic arithmetic operations, memory functions, and keyboard support. Great for learning event handling and state management.',
        'domain': 'web_development',
        'difficulty': 'beginner',
        'skills_required': ['HTML', 'CSS', 'JavaScript'],
        'skills_learned': ['State Management', 'Event Listeners', 'Math Operations', 'UI Design'],
        'estimated_hours': 12,
        'learning_outcomes': ['Manage application state', 'Handle edge cases', 'Implement keyboard shortcuts', 'Build intuitive UI'],
        'example_features': ['Basic arithmetic', 'Clear/reset', 'Decimal support', 'Keyboard input', 'Memory functions'],
        'tech_stack': ['HTML', 'CSS', 'JavaScript'],
        'prerequisites': [],
        'difficulty_level': 1,
        'resource_links': [],
        'github_examples': []
    },
    {
        'title': 'Recipe Finder App',
        'description': 'Create a recipe search application using Spoonacular API. Users can search for recipes, view ingredients, and save favorites.',
        'domain': 'web_development',
        'difficulty': 'beginner',
        'skills_required': ['HTML', 'CSS', 'JavaScript'],
        'skills_learned': ['API Integration', 'Search Functionality', 'Data Filtering', 'Local Storage'],
        'estimated_hours': 22,
        'learning_outcomes': ['Integrate third-party APIs', 'Implement search features', 'Handle complex JSON data', 'Save user preferences'],
        'example_features': ['Recipe search', 'Ingredient list', 'Cooking instructions', 'Save favorites', 'Filter by diet'],
        'tech_stack': ['HTML', 'CSS', 'JavaScript', 'Spoonacular API'],
        'prerequisites': [],
        'difficulty_level': 1,
        'resource_links': ['https://spoonacular.com/food-api'],
        'github_examples': []
    },
    
    # Web Development - Intermediate (10)
    {
        'title': 'Blog Platform with CMS',
        'description': 'Full-stack blog application with user authentication, rich text editor, comment system, and admin dashboard for content management.',
        'domain': 'web_development',
        'difficulty': 'intermediate',
        'skills_required': ['React', 'Node.js', 'MongoDB', 'Express'],
        'skills_learned': ['REST API Design', 'Authentication', 'CRUD Operations', 'Database Modeling', 'JWT'],
        'estimated_hours': 40,
        'learning_outcomes': ['Build RESTful APIs', 'Implement user authentication', 'Design database schemas', 'Create admin interfaces'],
        'example_features': ['User registration/login', 'Create/edit/delete posts', 'Rich text editor', 'Comments system', 'Categories and tags'],
        'tech_stack': ['React', 'Express', 'MongoDB', 'JWT', 'TinyMCE'],
        'prerequisites': ['Basic React', 'Node.js basics'],
        'difficulty_level': 3,
        'resource_links': ['https://www.mongodb.com/docs/', 'https://jwt.io/introduction'],
        'github_examples': []
    },
    {
        'title': 'E-commerce Store',
        'description': 'Complete e-commerce platform with product catalog, shopping cart, payment integration using Stripe, order management, and user accounts.',
        'domain': 'web_development',
        'difficulty': 'intermediate',
        'skills_required': ['React', 'Node.js', 'PostgreSQL', 'Stripe'],
        'skills_learned': ['Payment Integration', 'Cart Management', 'Order Processing', 'Complex State Management'],
        'estimated_hours': 60,
        'learning_outcomes': ['Integrate payment gateways', 'Manage shopping cart state', 'Handle transactions', 'Implement product catalog'],
        'example_features': ['Product listings', 'Shopping cart', 'Stripe checkout', 'Order history', 'Product search'],
        'tech_stack': ['Next.js', 'Express', 'PostgreSQL', 'Stripe API', 'Redis'],
        'prerequisites': ['React', 'Database basics'],
        'difficulty_level': 3,
        'resource_links': ['https://stripe.com/docs'],
        'github_examples': []
    },
    {
        'title': 'Real-time Chat Application',
        'description': 'WebSocket-based chat app with multiple rooms, private messaging, online status, typing indicators, and message history.',
        'domain': 'web_development',
        'difficulty': 'intermediate',
        'skills_required': ['React', 'Socket.io', 'Node.js', 'MongoDB'],
        'skills_learned': ['WebSocket Communication', 'Real-time State', 'Message Persistence', 'Event-driven Architecture'],
        'estimated_hours': 35,
        'learning_outcomes': ['Implement WebSocket connections', 'Handle real-time updates', 'Manage chat state', 'Build responsive UI'],
        'example_features': ['Multiple chat rooms', 'Private messages', 'Online status', 'Typing indicators', 'Message history'],
        'tech_stack': ['React', 'Socket.io', 'Express', 'MongoDB'],
        'prerequisites': ['React hooks', 'Node.js'],
        'difficulty_level': 3,
        'resource_links': ['https://socket.io/docs/'],
        'github_examples': []
    },
    {
        'title': 'Social Media Dashboard',
        'description': 'Analytics dashboard aggregating data from multiple social media platforms (Twitter, Instagram) with charts, insights, and scheduling features.',
        'domain': 'web_development',
        'difficulty': 'intermediate',
        'skills_required': ['React', 'Node.js', 'Chart.js'],
        'skills_learned': ['Data Visualization', 'API Integration', 'OAuth', 'Dashboard Design'],
        'estimated_hours': 45,
        'learning_outcomes': ['Create data visualizations', 'Integrate multiple APIs', 'Implement OAuth flow', 'Design analytics UIs'],
        'example_features': ['Multi-platform integration', 'Analytics charts', 'Post scheduling', 'Engagement metrics', 'Export reports'],
        'tech_stack': ['React', 'Node.js', 'Chart.js', 'Twitter API', 'Instagram API'],
        'prerequisites': ['React', 'API basics'],
        'difficulty_level': 3,
        'resource_links': ['https://www.chartjs.org/docs/'],
        'github_examples': []
    },
    {
        'title': 'Task Management Board (Trello Clone)',
        'description': 'Kanban-style task management with drag-and-drop, boards, lists, cards, labels, due dates, and team collaboration.',
        'domain': 'web_development',
        'difficulty': 'intermediate',
        'skills_required': ['React', 'Node.js', 'PostgreSQL'],
        'skills_learned': ['Drag and Drop', 'Complex State Management', 'Real-time Sync', 'Collaborative Features'],
        'estimated_hours': 50,
        'learning_outcomes': ['Implement drag-and-drop UI', 'Manage hierarchical data', 'Build collaborative features', 'Optimize performance'],
        'example_features': ['Drag-and-drop cards', 'Multiple boards', 'Labels and tags', 'Due dates', 'Team members'],
        'tech_stack': ['React', 'React Beautiful DnD', 'Express', 'PostgreSQL', 'Socket.io'],
        'prerequisites': ['React state management', 'REST APIs'],
        'difficulty_level': 3,
        'resource_links': ['https://github.com/atlassian/react-beautiful-dnd'],
        'github_examples': []
    },
    {
        'title': 'Video Streaming Platform',
        'description': 'YouTube-like platform with video upload, streaming, comments, likes, subscriptions, and recommendation engine.',
        'domain': 'web_development',
        'difficulty': 'intermediate',
        'skills_required': ['React', 'Node.js', 'MongoDB', 'AWS S3'],
        'skills_learned': ['Video Processing', 'Cloud Storage', 'Streaming', 'Recommendation Systems'],
        'estimated_hours': 70,
        'learning_outcomes': ['Handle video uploads', 'Implement video streaming', 'Build recommendation engine', 'Optimize media delivery'],
        'example_features': ['Video upload', 'HLS streaming', 'Comments system', 'Subscriptions', 'Video recommendations'],
        'tech_stack': ['React', 'Express', 'MongoDB', 'AWS S3', 'FFmpeg'],
        'prerequisites': ['Cloud basics', 'React'],
        'difficulty_level': 4,
        'resource_links': ['https://aws.amazon.com/s3/'],
        'github_examples': []
    },
    {
        'title': 'Job Board Platform',
        'description': 'Complete job posting and application platform with employer/candidate portals, resume uploads, search filters, and application tracking.',
        'domain': 'web_development',
        'difficulty': 'intermediate',
        'skills_required': ['React', 'Node.js', 'PostgreSQL'],
        'skills_learned': ['Multi-role Authentication', 'File Uploads', 'Advanced Search', 'Email Notifications'],
        'estimated_hours': 55,
        'learning_outcomes': ['Implement role-based access', 'Handle file uploads', 'Build search functionality', 'Send transactional emails'],
        'example_features': ['Job postings', 'Resume uploads', 'Advanced search', 'Application tracking', 'Email alerts'],
        'tech_stack': ['Next.js', 'Express', 'PostgreSQL', 'AWS S3', 'SendGrid'],
        'prerequisites': ['Full-stack basics', 'Database design'],
        'difficulty_level': 3,
        'resource_links': [],
        'github_examples': []
    },
    {
        'title': 'Online Code Editor',
        'description': 'Web-based code editor with syntax highlighting, multiple language support, code execution, and project saving features.',
        'domain': 'web_development',
        'difficulty': 'intermediate',
        'skills_required': ['React', 'Node.js', 'Monaco Editor'],
        'skills_learned': ['Code Execution', 'Sandboxing', 'Editor Integration', 'Language Support'],
        'estimated_hours': 48,
        'learning_outcomes': ['Integrate code editor', 'Execute code safely', 'Support multiple languages', 'Manage editor state'],
        'example_features': ['Syntax highlighting', 'Code execution', 'Multiple languages', 'Save projects', 'Share code'],
        'tech_stack': ['React', 'Monaco Editor', 'Express', 'Docker (for execution)', 'MongoDB'],
        'prerequisites': ['React', 'Docker basics'],
        'difficulty_level': 4,
        'resource_links': ['https://microsoft.github.io/monaco-editor/'],
        'github_examples': []
    },
    {
        'title': 'Expense Tracker with Analytics',
        'description': 'Personal finance manager with expense tracking, budget planning, category management, and detailed analytics with charts.',
        'domain': 'web_development',
        'difficulty': 'intermediate',
        'skills_required': ['React', 'Node.js', 'MongoDB'],
        'skills_learned': ['Data Visualization', 'Financial Calculations', 'Budget Management', 'Export Features'],
        'estimated_hours': 38,
        'learning_outcomes': ['Create financial dashboards', 'Implement budgeting logic', 'Build export features', 'Design data visualizations'],
        'example_features': ['Add expenses', 'Category management', 'Budget tracking', 'Analytics charts', 'Export to CSV'],
        'tech_stack': ['React', 'Chart.js', 'Express', 'MongoDB'],
        'prerequisites': ['React basics', 'REST APIs'],
        'difficulty_level': 2,
        'resource_links': [],
        'github_examples': []
    },
    {
        'title': 'URL Shortener Service',
        'description': 'Create a URL shortening service with custom aliases, click analytics, QR code generation, and API access.',
        'domain': 'web_development',
        'difficulty': 'intermediate',
        'skills_required': ['Node.js', 'MongoDB', 'Redis'],
        'skills_learned': ['URL Hashing', 'Caching Strategies', 'Analytics Tracking', 'API Design'],
        'estimated_hours': 30,
        'learning_outcomes': ['Implement URL shortening algorithm', 'Use caching effectively', 'Track analytics', 'Build public API'],
        'example_features': ['Shorten URLs', 'Custom aliases', 'Click tracking', 'QR codes', 'API access'],
        'tech_stack': ['Express', 'MongoDB', 'Redis', 'QR Code library'],
        'prerequisites': ['Node.js', 'Database basics'],
        'difficulty_level': 2,
        'resource_links': [],
        'github_examples': []
    },
    
    # Machine Learning (8)
    {
        'title': 'Customer Segmentation Analysis',
        'description': 'Use K-means clustering to segment customers based on purchasing behavior, demographics, and engagement metrics. Includes data preprocessing and visualization.',
        'domain': 'machine_learning',
        'difficulty': 'intermediate',
        'skills_required': ['Python', 'Pandas', 'scikit-learn'],
        'skills_learned': ['K-means Clustering', 'Data Preprocessing', 'Feature Engineering', 'Visualization'],
        'estimated_hours': 28,
        'learning_outcomes': ['Apply clustering algorithms', 'Preprocess real-world data', 'Visualize clusters', 'Interpret results'],
        'example_features': ['Data cleaning', 'Feature scaling', 'K-means clustering', 'Cluster visualization', 'Business insights'],
        'tech_stack': ['Python', 'Pandas', 'scikit-learn', 'Matplotlib', 'Seaborn'],
        'prerequisites': ['Python basics', 'Basic statistics'],
        'difficulty_level': 3,
        'resource_links': ['https://scikit-learn.org/stable/modules/clustering.html'],
        'github_examples': []
    },
    {
        'title': 'Sentiment Analysis Tool',
        'description': 'Build a sentiment classifier for product reviews or tweets using NLP. Train models, deploy as API, and create web interface.',
        'domain': 'machine_learning',
        'difficulty': 'intermediate',
        'skills_required': ['Python', 'NLP', 'scikit-learn'],
        'skills_learned': ['Text Processing', 'Model Training', 'API Development', 'NLP Techniques'],
        'estimated_hours': 35,
        'learning_outcomes': ['Process text data', 'Train classification models', 'Deploy ML models', 'Build prediction APIs'],
        'example_features': ['Text preprocessing', 'Sentiment classification', 'Model evaluation', 'REST API', 'Web UI'],
        'tech_stack': ['Python', 'NLTK', 'scikit-learn', 'Flask', 'React'],
        'prerequisites': ['Python', 'Machine learning basics'],
        'difficulty_level': 3,
        'resource_links': ['https://www.nltk.org/'],
        'github_examples': []
    },
    {
        'title': 'Image Classification with CNN',
        'description': 'Train a convolutional neural network to classify images (e.g., CIFAR-10 dataset). Implement data augmentation, model tuning, and deployment.',
        'domain': 'machine_learning',
        'difficulty': 'intermediate',
        'skills_required': ['Python', 'TensorFlow', 'Deep Learning'],
        'skills_learned': ['CNN Architecture', 'Image Processing', 'Model Training', 'Transfer Learning'],
        'estimated_hours': 42,
        'learning_outcomes': ['Build CNN models', 'Apply data augmentation', 'Use transfer learning', 'Optimize model performance'],
        'example_features': ['Data loading', 'CNN training', 'Transfer learning', 'Model evaluation', 'Prediction API'],
        'tech_stack': ['Python', 'TensorFlow', 'Keras', 'OpenCV', 'Flask'],
        'prerequisites': ['Deep learning basics', 'Python'],
        'difficulty_level': 4,
        'resource_links': ['https://www.tensorflow.org/tutorials'],
        'github_examples': []
    },
    {
        'title': 'Recommendation System',
        'description': 'Build a collaborative filtering recommendation engine for movies/products. Implement user-based and item-based filtering with evaluation metrics.',
        'domain': 'machine_learning',
        'difficulty': 'intermediate',
        'skills_required': ['Python', 'Pandas', 'scikit-learn'],
        'skills_learned': ['Collaborative Filtering', 'Matrix Factorization', 'Similarity Metrics', 'Evaluation'],
        'estimated_hours': 38,
        'learning_outcomes': ['Implement recommendation algorithms', 'Calculate similarity scores', 'Evaluate recommendations', 'Optimize for scale'],
        'example_features': ['User-based CF', 'Item-based CF', 'Matrix factorization', 'Evaluation metrics', 'API deployment'],
        'tech_stack': ['Python', 'Pandas', 'scikit-learn', 'Surprise library', 'Flask'],
        'prerequisites': ['Machine learning basics', 'Linear algebra'],
        'difficulty_level': 3,
        'resource_links': ['http://surpriselib.com/'],
        'github_examples': []
    },
    {
        'title': 'Time Series Forecasting',
        'description': 'Forecast stock prices or sales using ARIMA, LSTM, and Prophet models. Compare model performance and visualize predictions.',
        'domain': 'machine_learning',
        'difficulty': 'intermediate',
        'skills_required': ['Python', 'Pandas', 'Time Series'],
        'skills_learned': ['ARIMA', 'LSTM Networks', 'Time Series Analysis', 'Prophet'],
        'estimated_hours': 40,
        'learning_outcomes': ['Analyze time series data', 'Build forecasting models', 'Compare model performance', 'Handle seasonality'],
        'example_features': ['Data preprocessing', 'ARIMA modeling', 'LSTM training', 'Prophet forecasting', 'Model comparison'],
        'tech_stack': ['Python', 'statsmodels', 'TensorFlow', 'Prophet', 'Matplotlib'],
        'prerequisites': ['Time series basics', 'Python'],
        'difficulty_level': 4,
        'resource_links': ['https://facebook.github.io/prophet/'],
        'github_examples': []
    },
    {
        'title': 'Chatbot with NLP',
        'description': 'Create an intelligent chatbot using NLP and intent classification. Train on custom dataset and deploy with web interface.',
        'domain': 'machine_learning',
        'difficulty': 'advanced',
        'skills_required': ['Python', 'NLP', 'Deep Learning'],
        'skills_learned': ['Intent Recognition', 'Entity Extraction', 'Dialogue Management', 'Model Deployment'],
        'estimated_hours': 55,
        'learning_outcomes': ['Build conversational AI', 'Train intent classifiers', 'Manage dialogue flow', 'Deploy chatbots'],
        'example_features': ['Intent classification', 'Entity extraction', 'Response generation', 'Context handling', 'Web interface'],
        'tech_stack': ['Python', 'NLTK', 'TensorFlow', 'Flask', 'React'],
        'prerequisites': ['NLP basics', 'Deep learning'],
        'difficulty_level': 5,
        'resource_links': ['https://rasa.com/docs/'],
        'github_examples': []
    },
    {
        'title': 'Object Detection System',
        'description': 'Implement object detection using YOLO or Faster R-CNN. Detect and classify objects in images/video with bounding boxes.',
        'domain': 'machine_learning',
        'difficulty': 'advanced',
        'skills_required': ['Python', 'Deep Learning', 'Computer Vision'],
        'skills_learned': ['Object Detection', 'YOLO', 'Transfer Learning', 'Real-time Processing'],
        'estimated_hours': 50,
        'learning_outcomes': ['Implement object detection', 'Use pre-trained models', 'Process video streams', 'Optimize for real-time'],
        'example_features': ['YOLO implementation', 'Multiple object detection', 'Video processing', 'Bounding boxes', 'Real-time detection'],
        'tech_stack': ['Python', 'PyTorch', 'YOLO', 'OpenCV', 'Flask'],
        'prerequisites': ['Deep learning', 'Computer vision basics'],
        'difficulty_level': 5,
        'resource_links': ['https://pjreddie.com/darknet/yolo/'],
        'github_examples': []
    },
    {
        'title': 'Fraud Detection System',
        'description': 'Build an anomaly detection system for credit card fraud using supervised and unsupervised learning techniques.',
        'domain': 'machine_learning',
        'difficulty': 'advanced',
        'skills_required': ['Python', 'Machine Learning', 'Imbalanced Data'],
        'skills_learned': ['Anomaly Detection', 'Imbalanced Learning', 'Feature Engineering', 'Model Ensemble'],
        'estimated_hours': 45,
        'learning_outcomes': ['Handle imbalanced datasets', 'Detect anomalies', 'Build ensemble models', 'Evaluate with precision/recall'],
        'example_features': ['Data balancing', 'Anomaly detection', 'Ensemble methods', 'Real-time scoring', 'Alert system'],
        'tech_stack': ['Python', 'scikit-learn', 'XGBoost', 'Pandas', 'Flask'],
        'prerequisites': ['Machine learning', 'Imbalanced data handling'],
        'difficulty_level': 5,
        'resource_links': [],
        'github_examples': []
    },
    
    # Mobile Development (6)
    {
        'title': 'Weather Mobile App',
        'description': 'Cross-platform weather app with location services, 7-day forecast, weather alerts, and beautiful UI animations.',
        'domain': 'mobile_development',
        'difficulty': 'beginner',
        'skills_required': ['React Native', 'JavaScript'],
        'skills_learned': ['API Integration', 'Mobile UI', 'State Management', 'Location Services'],
        'estimated_hours': 25,
        'learning_outcomes': ['Build mobile UIs', 'Integrate APIs', 'Use device features', 'Handle permissions'],
        'example_features': ['Current weather', '7-day forecast', 'Location services', 'Weather alerts', 'Animations'],
        'tech_stack': ['React Native', 'Expo', 'Weather API', 'Async Storage'],
        'prerequisites': ['JavaScript basics'],
        'difficulty_level': 2,
        'resource_links': ['https://reactnative.dev/docs/getting-started'],
        'github_examples': []
    },
    {
        'title': 'Task Manager Mobile App',
        'description': 'Full-featured task management app with categories, reminders, notifications, sync across devices, and offline support.',
        'domain': 'mobile_development',
        'difficulty': 'intermediate',
        'skills_required': ['Flutter', 'Dart'],
        'skills_learned': ['Local Database', 'Notifications', 'Cross-platform Development', 'State Management'],
        'estimated_hours': 38,
        'learning_outcomes': ['Build Flutter apps', 'Implement local storage', 'Send notifications', 'Sync data'],
        'example_features': ['Create tasks', 'Categories', 'Push notifications', 'Offline mode', 'Cloud sync'],
        'tech_stack': ['Flutter', 'Dart', 'SQLite', 'Firebase'],
        'prerequisites': ['Dart basics'],
        'difficulty_level': 3,
        'resource_links': ['https://flutter.dev/docs'],
        'github_examples': []
    },
    {
        'title': 'Fitness Tracker App',
        'description': 'Track workouts, calories, steps, and progress. Integrate with device sensors, charts for analytics, and social sharing.',
        'domain': 'mobile_development',
        'difficulty': 'intermediate',
        'skills_required': ['React Native', 'JavaScript'],
        'skills_learned': ['Sensor Integration', 'Data Visualization', 'Health APIs', 'Chart Libraries'],
        'estimated_hours': 42,
        'learning_outcomes': ['Use device sensors', 'Track user activity', 'Build analytics', 'Integrate health APIs'],
        'example_features': ['Step counter', 'Workout tracking', 'Calorie calculator', 'Progress charts', 'Social sharing'],
        'tech_stack': ['React Native', 'HealthKit', 'Google Fit', 'Chart.js'],
        'prerequisites': ['React Native basics'],
        'difficulty_level': 3,
        'resource_links': [],
        'github_examples': []
    },
    {
        'title': 'Social Media App Clone',
        'description': 'Build Instagram-like app with photo sharing, filters, stories, comments, likes, and real-time notifications.',
        'domain': 'mobile_development',
        'difficulty': 'advanced',
        'skills_required': ['React Native', 'Firebase'],
        'skills_learned': ['Image Processing', 'Real-time Database', 'Push Notifications', 'Social Features'],
        'estimated_hours': 65,
        'learning_outcomes': ['Build social features', 'Process images', 'Implement real-time updates', 'Manage user feeds'],
        'example_features': ['Photo upload', 'Image filters', 'Stories', 'Comments/likes', 'Push notifications'],
        'tech_stack': ['React Native', 'Firebase', 'Image filters', 'Socket.io'],
        'prerequisites': ['React Native', 'Firebase'],
        'difficulty_level': 5,
        'resource_links': [],
        'github_examples': []
    },
    {
        'title': 'E-learning Mobile App',
        'description': 'Educational app with video lessons, quizzes, progress tracking, certificates, and offline download capabilities.',
        'domain': 'mobile_development',
        'difficulty': 'intermediate',
        'skills_required': ['Flutter', 'Dart', 'Firebase'],
        'skills_learned': ['Video Streaming', 'Quiz Logic', 'Progress Tracking', 'Offline Storage'],
        'estimated_hours': 50,
        'learning_outcomes': ['Stream videos', 'Build quiz systems', 'Track progress', 'Enable offline mode'],
        'example_features': ['Video lessons', 'Quizzes', 'Progress tracking', 'Certificates', 'Offline downloads'],
        'tech_stack': ['Flutter', 'Firebase', 'Video player', 'SQLite'],
        'prerequisites': ['Flutter basics'],
        'difficulty_level': 4,
        'resource_links': [],
        'github_examples': []
    },
    {
        'title': 'Food Delivery App',
        'description': 'Complete food ordering app with restaurant listings, menu browsing, cart, real-time order tracking, and payment integration.',
        'domain': 'mobile_development',
        'difficulty': 'advanced',
        'skills_required': ['React Native', 'Node.js', 'Google Maps API'],
        'skills_learned': ['Maps Integration', 'Real-time Tracking', 'Payment Integration', 'Complex UI'],
        'estimated_hours': 70,
        'learning_outcomes': ['Integrate maps', 'Track orders in real-time', 'Process payments', 'Build complex flows'],
        'example_features': ['Restaurant listings', 'Menu browsing', 'Cart management', 'Real-time tracking', 'Stripe payment'],
        'tech_stack': ['React Native', 'Node.js', 'Google Maps', 'Stripe', 'Socket.io'],
        'prerequisites': ['React Native', 'Backend basics'],
        'difficulty_level': 5,
        'resource_links': [],
        'github_examples': []
    },
    
    # Data Science (7)
    {
        'title': 'Sales Forecasting Dashboard',
        'description': 'Analyze historical sales data and forecast future trends using time series models. Create interactive dashboard with insights.',
        'domain': 'data_science',
        'difficulty': 'intermediate',
        'skills_required': ['Python', 'Pandas', 'Data Visualization'],
        'skills_learned': ['Time Series Forecasting', 'Data Analysis', 'Dashboard Creation', 'Business Intelligence'],
        'estimated_hours': 32,
        'learning_outcomes': ['Analyze sales data', 'Build forecasting models', 'Create dashboards', 'Generate insights'],
        'example_features': ['Data cleaning', 'Trend analysis', 'Forecasting', 'Interactive charts', 'Export reports'],
        'tech_stack': ['Python', 'Pandas', 'Plotly', 'Prophet', 'Streamlit'],
        'prerequisites': ['Python', 'Data analysis basics'],
        'difficulty_level': 3,
        'resource_links': [],
        'github_examples': []
    },
    {
        'title': 'COVID-19 Data Visualization',
        'description': 'Create comprehensive COVID-19 dashboard with maps, trends, comparisons across countries, and prediction models.',
        'domain': 'data_science',
        'difficulty': 'beginner',
        'skills_required': ['Python', 'Pandas', 'Matplotlib'],
        'skills_learned': ['Data Cleaning', 'Visualization', 'Geographical Data', 'Dashboard Design'],
        'estimated_hours': 22,
        'learning_outcomes': ['Work with real-world data', 'Create visualizations', 'Build dashboards', 'Present insights'],
        'example_features': ['Case trends', 'Country comparisons', 'Interactive maps', 'Growth rate charts', 'Predictions'],
        'tech_stack': ['Python', 'Pandas', 'Matplotlib', 'Plotly', 'Dash'],
        'prerequisites': ['Python basics'],
        'difficulty_level': 2,
        'resource_links': [],
        'github_examples': []
    },
    {
        'title': 'Stock Price Predictor',
        'description': 'Build stock price prediction system using LSTM neural networks. Fetch real-time data, train models, and visualize predictions.',
        'domain': 'data_science',
        'difficulty': 'advanced',
        'skills_required': ['Python', 'Deep Learning', 'Finance'],
        'skills_learned': ['LSTM Networks', 'Financial Data Analysis', 'Model Evaluation', 'Real-time Data'],
        'estimated_hours': 48,
        'learning_outcomes': ['Work with financial data', 'Build LSTM models', 'Evaluate predictions', 'Handle time series'],
        'example_features': ['Data fetching', 'LSTM training', 'Price prediction', 'Visualization', 'Model comparison'],
        'tech_stack': ['Python', 'TensorFlow', 'yfinance', 'Pandas', 'Matplotlib'],
        'prerequisites': ['Deep learning', 'Time series'],
        'difficulty_level': 5,
        'resource_links': [],
        'github_examples': []
    },
    {
        'title': 'Customer Churn Analysis',
        'description': 'Predict customer churn using classification models. Perform EDA, feature engineering, and build retention strategies.',
        'domain': 'data_science',
        'difficulty': 'intermediate',
        'skills_required': ['Python', 'Machine Learning', 'Business Analytics'],
        'skills_learned': ['Classification', 'Feature Engineering', 'Model Evaluation', 'Business Insights'],
        'estimated_hours': 35,
        'learning_outcomes': ['Analyze churn patterns', 'Build prediction models', 'Generate insights', 'Recommend strategies'],
        'example_features': ['EDA', 'Feature engineering', 'Model training', 'Evaluation', 'Business recommendations'],
        'tech_stack': ['Python', 'scikit-learn', 'Pandas', 'Seaborn'],
        'prerequisites': ['Machine learning basics'],
        'difficulty_level': 3,
        'resource_links': [],
        'github_examples': []
    },
    {
        'title': 'A/B Testing Analysis Platform',
        'description': 'Build platform for running and analyzing A/B tests. Calculate statistical significance, visualize results, and generate reports.',
        'domain': 'data_science',
        'difficulty': 'intermediate',
        'skills_required': ['Python', 'Statistics', 'Data Analysis'],
        'skills_learned': ['Hypothesis Testing', 'Statistical Significance', 'Experiment Design', 'Reporting'],
        'estimated_hours': 30,
        'learning_outcomes': ['Design experiments', 'Calculate significance', 'Analyze results', 'Create reports'],
        'example_features': ['Experiment setup', 'Statistical tests', 'Confidence intervals', 'Visualizations', 'Report generation'],
        'tech_stack': ['Python', 'SciPy', 'Pandas', 'Plotly', 'Streamlit'],
        'prerequisites': ['Statistics basics', 'Python'],
        'difficulty_level': 3,
        'resource_links': [],
        'github_examples': []
    },
    {
        'title': 'Text Analytics Dashboard',
        'description': 'Analyze large text datasets (reviews, tweets) for sentiment, topics, and trends. Create interactive dashboard.',
        'domain': 'data_science',
        'difficulty': 'intermediate',
        'skills_required': ['Python', 'NLP', 'Text Mining'],
        'skills_learned': ['Text Preprocessing', 'Topic Modeling', 'Sentiment Analysis', 'Dashboard Creation'],
        'estimated_hours': 38,
        'learning_outcomes': ['Process text data', 'Extract topics', 'Analyze sentiment', 'Build dashboards'],
        'example_features': ['Text preprocessing', 'Sentiment analysis', 'Topic modeling', 'Word clouds', 'Interactive dashboard'],
        'tech_stack': ['Python', 'NLTK', 'Gensim', 'Plotly', 'Streamlit'],
        'prerequisites': ['NLP basics', 'Python'],
        'difficulty_level': 3,
        'resource_links': [],
        'github_examples': []
    },
    {
        'title': 'Predictive Maintenance System',
        'description': 'Use sensor data to predict equipment failures. Build classification models, deploy API, and create monitoring dashboard.',
        'domain': 'data_science',
        'difficulty': 'advanced',
        'skills_required': ['Python', 'Machine Learning', 'IoT'],
        'skills_learned': ['Anomaly Detection', 'Time Series Classification', 'Model Deployment', 'Monitoring'],
        'estimated_hours': 52,
        'learning_outcomes': ['Work with sensor data', 'Detect anomalies', 'Predict failures', 'Deploy models'],
        'example_features': ['Data ingestion', 'Feature extraction', 'Model training', 'API deployment', 'Monitoring dashboard'],
        'tech_stack': ['Python', 'scikit-learn', 'Flask', 'Prometheus', 'Grafana'],
        'prerequisites': ['Machine learning', 'IoT basics'],
        'difficulty_level': 5,
        'resource_links': [],
        'github_examples': []
    },
    
    # DevOps (5)
    {
        'title': 'Dockerized Microservices',
        'description': 'Break monolithic app into microservices, containerize with Docker, orchestrate with Docker Compose, and implement API gateway.',
        'domain': 'devops',
        'difficulty': 'intermediate',
        'skills_required': ['Docker', 'Docker Compose', 'Microservices'],
        'skills_learned': ['Containerization', 'Service Orchestration', 'Networking', 'Docker Best Practices'],
        'estimated_hours': 35,
        'learning_outcomes': ['Create Dockerfiles', 'Orchestrate services', 'Configure networking', 'Implement API gateway'],
        'example_features': ['Docker containers', 'Docker Compose', 'Service discovery', 'API gateway', 'Health checks'],
        'tech_stack': ['Docker', 'Docker Compose', 'Nginx', 'Node.js', 'PostgreSQL'],
        'prerequisites': ['Docker basics', 'Backend development'],
        'difficulty_level': 3,
        'resource_links': ['https://docs.docker.com/'],
        'github_examples': []
    },
    {
        'title': 'CI/CD Pipeline with GitHub Actions',
        'description': 'Set up complete CI/CD pipeline with automated testing, building, security scanning, and deployment to cloud.',
        'domain': 'devops',
        'difficulty': 'intermediate',
        'skills_required': ['Git', 'GitHub Actions', 'Cloud'],
        'skills_learned': ['CI/CD', 'Automated Testing', 'Deployment Automation', 'Infrastructure as Code'],
        'estimated_hours': 28,
        'learning_outcomes': ['Configure CI/CD', 'Automate deployments', 'Run tests automatically', 'Implement security scanning'],
        'example_features': ['Automated tests', 'Build pipeline', 'Security scanning', 'Auto deployment', 'Rollback'],
        'tech_stack': ['GitHub Actions', 'Docker', 'AWS/GCP', 'Terraform'],
        'prerequisites': ['Git', 'Cloud basics'],
        'difficulty_level': 3,
        'resource_links': ['https://docs.github.com/actions'],
        'github_examples': []
    },
    {
        'title': 'Kubernetes Cluster Deployment',
        'description': 'Deploy application on Kubernetes cluster with auto-scaling, load balancing, monitoring, and rolling updates.',
        'domain': 'devops',
        'difficulty': 'advanced',
        'skills_required': ['Kubernetes', 'Docker', 'Cloud'],
        'skills_learned': ['K8s Orchestration', 'Auto-scaling', 'Load Balancing', 'Cluster Management'],
        'estimated_hours': 45,
        'learning_outcomes': ['Deploy to Kubernetes', 'Configure auto-scaling', 'Implement load balancing', 'Monitor clusters'],
        'example_features': ['K8s deployment', 'Auto-scaling', 'Load balancing', 'Rolling updates', 'Monitoring'],
        'tech_stack': ['Kubernetes', 'Docker', 'Helm', 'Prometheus', 'Grafana'],
        'prerequisites': ['Docker', 'Kubernetes basics'],
        'difficulty_level': 5,
        'resource_links': ['https://kubernetes.io/docs/'],
        'github_examples': []
    },
    {
        'title': 'Infrastructure as Code with Terraform',
        'description': 'Provision cloud infrastructure using Terraform. Create reusable modules, manage state, and implement best practices.',
        'domain': 'devops',
        'difficulty': 'intermediate',
        'skills_required': ['Terraform', 'Cloud (AWS/GCP)', 'DevOps'],
        'skills_learned': ['Infrastructure as Code', 'Cloud Provisioning', 'State Management', 'Terraform Modules'],
        'estimated_hours': 32,
        'learning_outcomes': ['Write Terraform configs', 'Provision infrastructure', 'Create modules', 'Manage state'],
        'example_features': ['Infrastructure provisioning', 'Reusable modules', 'State management', 'Multi-environment', 'CI/CD integration'],
        'tech_stack': ['Terraform', 'AWS/GCP', 'GitHub Actions'],
        'prerequisites': ['Cloud basics', 'DevOps concepts'],
        'difficulty_level': 3,
        'resource_links': ['https://www.terraform.io/docs'],
        'github_examples': []
    },
    {
        'title': 'Monitoring and Logging Stack',
        'description': 'Set up complete observability stack with Prometheus for metrics, Grafana for dashboards, and ELK for logs.',
        'domain': 'devops',
        'difficulty': 'intermediate',
        'skills_required': ['Linux', 'Docker', 'Monitoring'],
        'skills_learned': ['Monitoring Setup', 'Log Aggregation', 'Dashboard Creation', 'Alerting'],
        'estimated_hours': 38,
        'learning_outcomes': ['Configure monitoring', 'Aggregate logs', 'Create dashboards', 'Set up alerts'],
        'example_features': ['Prometheus metrics', 'Grafana dashboards', 'ELK stack', 'Alert manager', 'Custom metrics'],
        'tech_stack': ['Prometheus', 'Grafana', 'Elasticsearch', 'Logstash', 'Kibana'],
        'prerequisites': ['Docker', 'Linux basics'],
        'difficulty_level': 4,
        'resource_links': [],
        'github_examples': []
    },
    
    # IoT (4)
    {
        'title': 'Smart Home Automation',
        'description': 'Build IoT system to control home devices with sensors, actuators, mobile app, and voice control integration.',
        'domain': 'iot',
        'difficulty': 'intermediate',
        'skills_required': ['Arduino', 'Python', 'MQTT'],
        'skills_learned': ['IoT Protocols', 'Sensor Integration', 'Device Control', 'Mobile Integration'],
        'estimated_hours': 42,
        'learning_outcomes': ['Work with sensors', 'Implement MQTT', 'Control devices', 'Build mobile app'],
        'example_features': ['Temperature sensors', 'Light control', 'Motion detection', 'Mobile app', 'Voice control'],
        'tech_stack': ['Arduino', 'Raspberry Pi', 'MQTT', 'Node.js', 'React Native'],
        'prerequisites': ['Basic electronics', 'Programming basics'],
        'difficulty_level': 3,
        'resource_links': [],
        'github_examples': []
    },
    {
        'title': 'Weather Station',
        'description': 'Create IoT weather station with multiple sensors, data logging, cloud sync, and web dashboard for visualization.',
        'domain': 'iot',
        'difficulty': 'beginner',
        'skills_required': ['Arduino', 'Python'],
        'skills_learned': ['Sensor Reading', 'Data Logging', 'Cloud Integration', 'Visualization'],
        'estimated_hours': 28,
        'learning_outcomes': ['Read sensor data', 'Log data locally', 'Sync to cloud', 'Create dashboards'],
        'example_features': ['Temperature/humidity sensors', 'Data logging', 'Cloud sync', 'Web dashboard', 'Historical data'],
        'tech_stack': ['Arduino', 'Python', 'Firebase', 'Chart.js'],
        'prerequisites': ['Basic electronics'],
        'difficulty_level': 2,
        'resource_links': [],
        'github_examples': []
    },
    {
        'title': 'Plant Watering System',
        'description': 'Automated plant watering with soil moisture sensors, water pump control, scheduling, and mobile notifications.',
        'domain': 'iot',
        'difficulty': 'beginner',
        'skills_required': ['Arduino', 'Sensors'],
        'skills_learned': ['Sensor Integration', 'Automation Logic', 'Hardware Control', 'Notifications'],
        'estimated_hours': 25,
        'learning_outcomes': ['Read soil moisture', 'Control water pump', 'Implement automation', 'Send notifications'],
        'example_features': ['Soil moisture sensing', 'Automatic watering', 'Manual control', 'Schedule', 'Mobile alerts'],
        'tech_stack': ['Arduino', 'Soil sensors', 'Relay module', 'IFTTT'],
        'prerequisites': ['Basic electronics'],
        'difficulty_level': 2,
        'resource_links': [],
        'github_examples': []
    },
    {
        'title': 'Security Camera System',
        'description': 'Build IoT security system with camera, motion detection, cloud storage, and mobile alerts with live streaming.',
        'domain': 'iot',
        'difficulty': 'intermediate',
        'skills_required': ['Raspberry Pi', 'Python', 'Computer Vision'],
        'skills_learned': ['Video Streaming', 'Motion Detection', 'Cloud Storage', 'Real-time Alerts'],
        'estimated_hours': 48,
        'learning_outcomes': ['Capture video', 'Detect motion', 'Stream live', 'Store in cloud'],
        'example_features': ['Live streaming', 'Motion detection', 'Cloud storage', 'Mobile alerts', 'Recording'],
        'tech_stack': ['Raspberry Pi', 'Python', 'OpenCV', 'AWS S3', 'WebRTC'],
        'prerequisites': ['Raspberry Pi basics', 'Python'],
        'difficulty_level': 4,
        'resource_links': [],
        'github_examples': []
    }
]


async def seed_project_templates():
    """Seed project templates into database."""
    # Create async engine
    engine = create_async_engine(settings.get_async_database_url(), echo=False)
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        try:
            print(f"Seeding {len(PROJECT_TEMPLATES)} project templates...")
            
            # Create project templates
            for template_data in PROJECT_TEMPLATES:
                template = ProjectTemplate(
                    id=uuid.uuid4(),
                    **template_data
                )
                session.add(template)
            
            # Commit all templates
            await session.commit()
            
            # Count by domain and difficulty
            by_domain = {}
            by_difficulty = {}
            for template in PROJECT_TEMPLATES:
                domain = template['domain']
                difficulty = template['difficulty']
                by_domain[domain] = by_domain.get(domain, 0) + 1
                by_difficulty[difficulty] = by_difficulty.get(difficulty, 0) + 1
            
            print(f"\n✓ Successfully seeded {len(PROJECT_TEMPLATES)} project templates!")
            print(f"\nBreakdown by domain:")
            for domain, count in sorted(by_domain.items()):
                print(f"  - {domain.replace('_', ' ').title()}: {count}")
            print(f"\nBreakdown by difficulty:")
            for difficulty, count in sorted(by_difficulty.items()):
                print(f"  - {difficulty.title()}: {count}")
            
        except Exception as e:
            print(f"\n✗ Error seeding templates: {str(e)}")
            await session.rollback()
            raise
        finally:
            await engine.dispose()


if __name__ == "__main__":
    print("=" * 60)
    print("PROJECT TEMPLATE SEEDING SCRIPT")
    print("=" * 60)
    asyncio.run(seed_project_templates())
    print("=" * 60)

