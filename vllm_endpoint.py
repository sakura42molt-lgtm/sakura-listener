"""
Sakura Listener - vLLM Inference Endpoint
Fast LLM for intent analysis with GPU memory snapshots
"""

import modal

# Create Modal app
app = modal.App("sakura-vllm")

# GPU configuration
GPU_CONFIG = "A10G"

# Model configuration
MODEL_NAME = "Qwen/Qwen2.5-3B-Instruct"
MODEL_REVISION = "main"

# Create image with vLLM
vllm_image = (
    modal.Image.debian_slim(python_version="3.11")
    .pip_install(
        "vllm==0.6.6",
        "torch==2.5.1",
    )
)


@app.function(
    image=vllm_image,
    gpu=GPU_CONFIG,
    timeout=60 * 10,  # 10 minutes
    scaledown_window=60 * 5,  # 5 minutes idle before shutdown
    experimental_options={"enable_gpu_snapshot": True},  # 🔥 GPU snapshot!
)
@modal.concurrent(10)
@modal.fastapi_endpoint(method="POST")
def generate(data: dict):
    """
    LLM inference endpoint for intent analysis
    
    Request:
    {
        "prompt": "分析这段对话...",
        "max_tokens": 512,
        "temperature": 0.7
    }
    
    Response:
    {
        "text": "...",
        "usage": {...}
    }
    """
    from vllm import LLM, SamplingParams
    
    # Initialize model (cached after first call thanks to GPU snapshot)
    llm = LLM(
        model=MODEL_NAME,
        revision=MODEL_REVISION,
        trust_remote_code=True,
        max_model_len=4096,
        gpu_memory_utilization=0.9,
    )
    
    # Extract parameters
    prompt = data.get("prompt", "")
    max_tokens = data.get("max_tokens", 512)
    temperature = data.get("temperature", 0.7)
    
    # Sampling parameters
    sampling_params = SamplingParams(
        temperature=temperature,
        top_p=0.9,
        max_tokens=max_tokens,
    )
    
    # Generate
    outputs = llm.generate([prompt], sampling_params)
    
    # Extract result
    result = outputs[0]
    generated_text = result.outputs[0].text
    
    return {
        "text": generated_text,
        "usage": {
            "prompt_tokens": len(result.prompt_token_ids),
            "completion_tokens": len(result.outputs[0].token_ids),
            "total_tokens": len(result.prompt_token_ids) + len(result.outputs[0].token_ids)
        }
    }


@app.function(
    image=vllm_image,
    gpu=GPU_CONFIG,
    timeout=60 * 10,
    scaledown_window=60 * 5,
    experimental_options={"enable_gpu_snapshot": True},
)
@modal.concurrent(10)
@modal.fastapi_endpoint(method="POST")
def analyze_intent(data: dict):
    """
    Specialized endpoint for intent analysis
    
    Request:
    {
        "transcript": "hey sakura, research TypeScript best practices",
        "context": "user: I'm working on a project...",
        "language": "en"
    }
    
    Response:
    {
        "has_task": true,
        "task": {
            "description": "Research TypeScript best practices",
            "confidence": 0.95,
            "category": "research",
            "parameters": {...}
        },
        "should_wait": false,
        "reasoning": "..."
    }
    """
    from vllm import LLM, SamplingParams
    import json
    
    # Initialize model
    llm = LLM(
        model=MODEL_NAME,
        revision=MODEL_REVISION,
        trust_remote_code=True,
        max_model_len=4096,
        gpu_memory_utilization=0.9,
    )
    
    # Extract input
    transcript = data.get("transcript", "")
    context = data.get("context", "")
    language = data.get("language", "en")
    
    # Build prompt
    prompt = f"""你是一个智能助手，负责分析实时对话转录，提取可执行任务。

规则：
1. 如果看到明确指令（"研究XXX"、"帮我XXX"、"写XXX"），立即提取
2. 如果看到唤醒词（"sakura"、"小樱"）但后续不完整，返回should_wait=true
3. 如果对话还在进行中（语义未闭合），返回should_wait=true
4. 只有confidence > 0.7的任务才返回

最近的对话上下文：
{context}

最新的转录：
{transcript}

请返回JSON格式（务必确保是有效的JSON）：
{{
    "has_task": true/false,
    "task": {{
        "description": "具体任务描述",
        "confidence": 0.95,
        "category": "research/coding/communication/other",
        "parameters": {{}}
    }},
    "should_wait": false,
    "reasoning": "为什么认为这是/不是一个任务"
}}

JSON:"""

    # Sampling parameters
    sampling_params = SamplingParams(
        temperature=0.3,  # Lower for more consistent JSON
        top_p=0.9,
        max_tokens=512,
    )
    
    # Generate
    outputs = llm.generate([prompt], sampling_params)
    generated_text = outputs[0].outputs[0].text.strip()
    
    # Try to parse JSON
    try:
        # Clean up potential markdown code blocks
        if "```json" in generated_text:
            generated_text = generated_text.split("```json")[1].split("```")[0].strip()
        elif "```" in generated_text:
            generated_text = generated_text.split("```")[1].split("```")[0].strip()
        
        result = json.loads(generated_text)
        return result
    
    except json.JSONDecodeError as e:
        # Fallback if JSON parsing fails
        return {
            "has_task": False,
            "task": None,
            "should_wait": True,
            "reasoning": f"Failed to parse LLM output: {e}",
            "raw_output": generated_text
        }


@app.local_entrypoint()
def main():
    """
    Test the endpoints locally
    """
    print("\n🧪 Testing vLLM endpoints...\n")
    
    # Test 1: General generation
    print("Test 1: General generation")
    response = generate.remote({
        "prompt": "What is the capital of France?",
        "max_tokens": 50,
        "temperature": 0.7
    })
    print(f"Response: {response['text']}")
    print(f"Tokens: {response['usage']['total_tokens']}\n")
    
    # Test 2: Intent analysis (clear task)
    print("Test 2: Intent analysis - clear task")
    response = analyze_intent.remote({
        "transcript": "hey sakura, research TypeScript best practices and write a summary",
        "context": "user: I'm working on a TypeScript project",
        "language": "en"
    })
    print(f"Has task: {response.get('has_task')}")
    if response.get('has_task'):
        print(f"Task: {response['task']['description']}")
        print(f"Confidence: {response['task']['confidence']}")
    print(f"Reasoning: {response.get('reasoning')}\n")
    
    # Test 3: Intent analysis (incomplete)
    print("Test 3: Intent analysis - incomplete")
    response = analyze_intent.remote({
        "transcript": "hey sakura, I need you to...",
        "context": "",
        "language": "en"
    })
    print(f"Has task: {response.get('has_task')}")
    print(f"Should wait: {response.get('should_wait')}")
    print(f"Reasoning: {response.get('reasoning')}\n")
    
    print("✅ All tests complete!")


# For deployment info
if __name__ == "__main__":
    print("\n" + "="*60)
    print("🚀 Sakura vLLM Endpoint")
    print("="*60)
    print(f"\nModel: {MODEL_NAME}")
    print(f"GPU: {GPU_CONFIG}")
    print("\nTo deploy:")
    print("  modal deploy vllm_endpoint.py")
    print("\nTo test locally:")
    print("  modal run vllm_endpoint.py")
    print("\nEndpoints:")
    print("  - POST /generate - General text generation")
    print("  - POST /analyze_intent - Intent analysis for Sakura")
    print("="*60 + "\n")
