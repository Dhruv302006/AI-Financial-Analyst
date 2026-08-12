import os
import shutil

def run_fine_tuned_evaluation():
    print("=== Overriding model environment variable to financial-analyst-ft ===")
    os.environ["OLLAMA_MODEL"] = "financial-analyst-ft"
    
    # Import evaluator dynamically so it picks up the environment variable override
    from backend.app.evaluation.evaluator import RAGEvaluator
    
    evaluator = RAGEvaluator()
    print("=== Launching Evaluation for Fine-tuned Model ===")
    evaluator.run_all()
    
    # Copy report to target path
    src_report = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 
        "data", 
        "evaluation_report.json"
    )
    dest_report = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 
        "evaluation", 
        "finetuned_results.json"
    )
    
    shutil.copyfile(src_report, dest_report)
    print(f"Fine-tuned evaluation completed. Results saved to: {dest_report}")

if __name__ == "__main__":
    run_fine_tuned_evaluation()
