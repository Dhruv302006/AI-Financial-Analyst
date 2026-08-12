import os
import shutil
import importlib

def run_evaluation(model_name: str, dest_path: str):
    print(f"\n==================================================")
    print(f"Running Evaluation for Model: {model_name}")
    print(f"==================================================")
    
    # Set the environment variable before importing or running
    os.environ["OLLAMA_MODEL"] = model_name
    
    # Import the evaluator dynamically
    import backend.app.evaluation.evaluator as eval_module
    
    # Re-import get_llm_provider to make sure it loads the new OLLAMA_MODEL
    from backend.app import config
    importlib.reload(config)
    
    # Instantiate and run
    evaluator = eval_module.RAGEvaluator()
    evaluator.run_all()
    
    # Copy output report
    src_report = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 
        "data", 
        "evaluation_report.json"
    )
    
    shutil.copyfile(src_report, dest_path)
    print(f"Evaluation completed for {model_name}. Results saved to: {dest_path}")

def run_all_comparisons():
    # 1. Target directory
    eval_dir = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 
        "evaluation"
    )
    os.makedirs(eval_dir, exist_ok=True)
    
    base_1b_path = os.path.join(eval_dir, "llama32_1b_base_results.json")
    ft_1b_path = os.path.join(eval_dir, "llama32_1b_finetuned_results.json")
    
    # 2. Run Llama 3.2 1B Base
    run_evaluation("llama3.2:1b", base_1b_path)
    
    # 3. Run Llama 3.2 1B Fine-tuned
    run_evaluation("financial-analyst-ft", ft_1b_path)
    
    # Duplicate copy for compatibility
    ft_compat_path = os.path.join(eval_dir, "llama32_1b_finetuned_results.json")
    shutil.copyfile(ft_1b_path, ft_compat_path)
    
    print("\nAll comparative runs finished successfully!")

if __name__ == "__main__":
    run_all_comparisons()
