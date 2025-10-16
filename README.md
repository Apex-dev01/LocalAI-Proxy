# LocalAI-Proxy
Local API proxy for running any locally downloaded AI model via a web server (Python)

## Usage

### Prerequisites

Before running the LocalAI-Proxy server, ensure you have the following installed:

1. **Python 3** - Python 3.7 or higher is required
   ```bash
   # Check your Python version
   python3 --version
   ```

2. **Flask** - Web framework for the proxy server
   ```bash
   pip install flask
   ```

3. **Ollama** - Local AI model runner
   - Download and install from [ollama.ai](https://ollama.ai)
   - Verify installation:
     ```bash
     ollama --version
     ```

### Running the Flask Server

Once prerequisites are installed, start the Flask server:

```bash
python3 server.py
```

The server will start on `http://localhost:5000` by default.

### Example Usage with DeepSeek

#### Step 1: Pull and run the DeepSeek model

First, ensure Ollama is running with the DeepSeek model:

```bash
ollama run deepseek-r1
```

#### Step 2: Query the proxy

**Using curl:**

```bash
curl -X POST http://localhost:5000/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "model": "deepseek-r1",
    "prompt": "Explain quantum computing in simple terms"
  }'
```

**Using a web browser:**

Navigate to:
```
http://localhost:5000/api/generate?model=deepseek-r1&prompt=Hello,%20how%20are%20you?
```

### Extending to Other Local Models

The LocalAI-Proxy is designed to work with any model available through Ollama. To use a different model:

1. **Pull the desired model:**
   ```bash
   # Example: Using Llama 2
   ollama pull llama2
   
   # Example: Using Mistral
   ollama pull mistral
   
   # Example: Using CodeLlama
   ollama pull codellama
   ```

2. **Run the model:**
   ```bash
   ollama run <model-name>
   ```

3. **Update your API requests:**
   Simply change the `model` parameter in your requests:
   ```bash
   curl -X POST http://localhost:5000/api/generate \
     -H "Content-Type: application/json" \
     -d '{
       "model": "llama2",
       "prompt": "Your question here"
     }'
   ```

4. **Available models:**
   List all locally available models:
   ```bash
   ollama list
   ```

The proxy automatically routes requests to the appropriate model through Ollama, making it easy to switch between different AI models without code changes.
