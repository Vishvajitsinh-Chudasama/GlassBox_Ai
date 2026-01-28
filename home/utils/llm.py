from llama_cpp import Llama
import dspy
import os


class MediPhiLLM:
    def __init__(self, model_path: str):
        # Check if GPU is available
        gpu_available = os.environ.get('CUDA_AVAILABLE', 'true').lower() == 'true'
        
        self.llm = Llama(
            model_path=model_path,
            n_ctx=8192,  # Increased to 8192 (better utilization, still fast)
            n_threads=os.cpu_count() or 4,  # Use all CPU threads
            n_gpu_layers=-1,  # Load ALL layers on GPU for maximum speed
            n_batch=512,  # Larger batch size for faster processing
            n_thread_batch=os.cpu_count() or 4,  # CPU threads for batch processing
            verbose=False,  # Disable verbose logging for speed
        )
        print(f"✓ LLM loaded with GPU acceleration (context: 8192 tokens, all layers on GPU)")

    def generate(self, prompt: str) -> str:
        # Optimized generation parameters for faster inference
        response = self.llm(
            prompt,
            max_tokens=300,
            temperature=0.4,
            top_p=0.9,  # Nucleus sampling for faster generation
            top_k=40,   # Limit top-K for faster sampling
            repeat_penalty=1.1,  # Prevent repetition
        )
        return response["choices"][0]["text"].strip()


class DSPyLocalLLM(dspy.LM):
    """
    Correct DSPy adapter for llama.cpp
    """

    def __init__(self, base_llm: MediPhiLLM):
        super().__init__(model="local-gguf")
        self.base_llm = base_llm

    def __call__(self, messages=None, **kwargs) -> str:
        """
        DSPy passes messages=[{role, content}, ...]
        """

        if not messages:
            return ""

        prompt = "\n".join(
            msg["content"] for msg in messages if msg["role"] == "user"
        )

        return self.base_llm.generate(prompt)
