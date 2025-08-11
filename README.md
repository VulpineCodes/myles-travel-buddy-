# Myles - Your Travel Buddy

Myles is an interactive travel guide application that helps you plan your trips by providing personalized information about destinations, local insights, and flight search capabilities.

## Features

- Interactive chat with a virtual local guide
- Detailed country information and travel guides
- Flight search functionality
- Personalized travel recommendations
- Support for dietary restrictions and preferences

## Setup

1. Clone this repository
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Create a `.env` file in the project root with the following variables:
   ```
   GOOGLE_SEARCH_API=your_serpapi_key
   REDDIT_CLIENT_ID=your_reddit_client_id
   REDDIT_CLIENT_SECRET=your_reddit_client_secret
   REDDIT_USER_AGENT=your_reddit_user_agent
   REQUESTS_CA_BUNDLE=path_to_certificate_if_needed
   ```

## Running the Application

To start the application, run:
```bash
streamlit run app.py
```

The application will be available at `http://localhost:8501`

## Supported Countries

Currently, Myles provides detailed guides for:
- Japan
- Ghana
- France
- Italy
- Egypt
- India

More countries will be added in future updates.

## Contributing

Feel free to submit issues and enhancement requests! 