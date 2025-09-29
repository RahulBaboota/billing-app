# 🚀 Streamlit Cloud Deployment Guide

## Files Required for Deployment

1. **`app.py`** - Main Streamlit application
2. **`requirements.txt`** - Python dependencies
3. **`packages.txt`** - System packages (for WeasyPrint)
4. **`billing_agent/`** - Package directory with your code
5. **`billing_info/`** - Templates and pricing data
6. **`.streamlit/secrets.toml`** - Secrets configuration

## Quick Deployment Steps

1. **Push to GitHub**: Upload your code to a GitHub repository
2. **Go to [share.streamlit.io](https://share.streamlit.io)**
3. **Connect your GitHub account**
4. **Select your repository and main file (`app.py`)**
5. **Set secrets in the Streamlit Cloud dashboard**

## Environment Variables Needed

Set these in your Streamlit Cloud secrets:

```toml
OPENAI_API_KEY = "your-openai-api-key"
OPENAI_MODEL = "gpt-3.5-turbo"  # or gpt-4
```

## Features

- ✅ **Chat Interface**: Natural language invoice generation
- ✅ **Product Database**: Pre-loaded with your inventory
- ⚠️ **PDF Generation**: May not work on all cloud platforms (HTML fallback provided)
- ✅ **Responsive Design**: Works on desktop and mobile

## Troubleshooting

- **PDF not working?** Use the HTML download option as fallback
- **Missing dependencies?** Check that `requirements.txt` includes all packages
- **Import errors?** Ensure all files are in the correct directory structure

## File Structure
```
billing-agent/
├── app.py                    # Main app
├── requirements.txt          # Python dependencies
├── packages.txt              # System packages
├── billing_agent/            # Your package
│   ├── __init__.py
│   ├── bill_tool.py
│   └── system_prompt.py
├── billing_info/             # Templates and data
│   ├── bill_template.html
│   └── pricing.json
└── .streamlit/
    └── secrets.toml          # Your secrets
```

## Local Testing

```bash
# Activate virtual environment
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run locally
streamlit run app.py
```
