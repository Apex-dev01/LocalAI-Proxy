#!/usr/bin/env python3
"""
LocalAI Proxy Server
A Flask-based proxy server for running local AI models via Ollama.
"""

from flask import Flask, request, jsonify, Response
import subprocess
import json
import logging
from typing import Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Configuration
DEFAULT_PORT = 5000
DEFAULT_HOST = 'localhost'

# Model configurations
# TODO: Extend this dictionary to add more models as needed
MODEL_CONFIGS = {
    'deepseek-r1': {
        'command': ['ollama', 'run', 'deepseek-r1'],
        'description': 'DeepSeek R1 model via Ollama'
    },
    # Add more models here in the future
    # 'llama2': {
    #     'command': ['ollama', 'run', 'llama2'],
    #     'description': 'Llama 2 model via Ollama'
    # },
}


def run_model_command(model_name: str, prompt: str) -> Optional[str]:
    """
    Execute the model command with the given prompt.
    
    Args:
        model_name: Name of the model to run
        prompt: The prompt to send to the model
    
    Returns:
        Model response as string, or None if error occurred
    """
    if model_name not in MODEL_CONFIGS:
        logger.error(f"Model {model_name} not found in configurations")
        return None
    
    try:
        model_config = MODEL_CONFIGS[model_name]
        command = model_config['command'].copy()
        
        # Run the command and capture output
        process = subprocess.Popen(
            command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        stdout, stderr = process.communicate(input=prompt, timeout=60)
        
        if process.returncode != 0:
            logger.error(f"Command failed with error: {stderr}")
            return None
        
        return stdout
    
    except subprocess.TimeoutExpired:
        logger.error("Command timed out")
        process.kill()
        return None
    except Exception as e:
        logger.error(f"Error running model: {str(e)}")
        return None


@app.route('/', methods=['GET'])
def home():
    """Home endpoint - returns API information."""
    return jsonify({
        'service': 'LocalAI Proxy Server',
        'version': '1.0.0',
        'available_models': list(MODEL_CONFIGS.keys()),
        'endpoints': {
            '/': 'This information page',
            '/models': 'List all available models',
            '/generate': 'Generate text using a model (POST)'
        }
    })


@app.route('/models', methods=['GET'])
def list_models():
    """List all available models with their configurations."""
    models_info = {
        name: {'description': config['description']}
        for name, config in MODEL_CONFIGS.items()
    }
    return jsonify({
        'models': models_info,
        'count': len(models_info)
    })


@app.route('/generate', methods=['POST'])
def generate():
    """
    Generate text using the specified model.
    
    Expected JSON payload:
    {
        "model": "deepseek-r1",
        "prompt": "Your prompt here"
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
        
        model_name = data.get('model')
        prompt = data.get('prompt')
        
        if not model_name:
            return jsonify({'error': 'Model name is required'}), 400
        
        if not prompt:
            return jsonify({'error': 'Prompt is required'}), 400
        
        if model_name not in MODEL_CONFIGS:
            return jsonify({
                'error': f'Model {model_name} not found',
                'available_models': list(MODEL_CONFIGS.keys())
            }), 404
        
        logger.info(f"Processing request for model: {model_name}")
        
        # Run the model command
        response = run_model_command(model_name, prompt)
        
        if response is None:
            return jsonify({'error': 'Failed to generate response'}), 500
        
        return jsonify({
            'model': model_name,
            'prompt': prompt,
            'response': response
        })
    
    except Exception as e:
        logger.error(f"Error in generate endpoint: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500


# TODO: Add more endpoints for different model interactions
# Ideas for future endpoints:
# - /stream: Stream responses for real-time generation
# - /embed: Generate embeddings for text
# - /chat: Multi-turn conversation endpoint
# - /models/<model_name>/health: Check if a specific model is available


if __name__ == '__main__':
    logger.info(f"Starting LocalAI Proxy Server on {DEFAULT_HOST}:{DEFAULT_PORT}")
    logger.info(f"Available models: {', '.join(MODEL_CONFIGS.keys())}")
    app.run(host=DEFAULT_HOST, port=DEFAULT_PORT, debug=True)
