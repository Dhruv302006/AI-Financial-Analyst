import os
import torch
from datasets import load_dataset
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
    TrainingArguments,
)
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from trl import SFTTrainer

# Controlled QLoRA Fine-Tuning Configuration
BASE_MODEL = "meta-llama/Llama-3.2-1B-Instruct"
OUTPUT_DIR = "./models/financial-analyst-lora"
DATASET_PATH = "./evaluation/finetuning_dataset_clean.jsonl"

def train():
    print(f"Loading training dataset from: {DATASET_PATH}...")
    if not os.path.exists(DATASET_PATH):
        raise FileNotFoundError(f"Clean training dataset not found at {DATASET_PATH}. Run dataset generator first.")

    # 1. Configure BitsAndBytes 4-bit Quantization
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
        bnb_4bit_compute_dtype=torch.float16,
    )

    # 2. Load Base Model and Tokenizer
    print(f"Loading base model: {BASE_MODEL}...")
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL, trust_remote_code=True)
    tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"

    model = AutoModelForCausalLM.from_pretrained(
        BASE_MODEL,
        quantization_config=bnb_config,
        device_map="auto",
        trust_remote_code=True,
    )
    
    # Prepare model for k-bit training
    model = prepare_model_for_kbit_training(model)

    # 3. Configure LoRA Parameters
    lora_config = LoraConfig(
        r=8,                       # LoRA Rank
        lora_alpha=16,             # LoRA Alpha scaling factor
        target_modules=["q_proj", "v_proj", "k_proj", "o_proj"],
        lora_dropout=0.05,         # LoRA Dropout
        bias="none",
        task_type="CAUSAL_LM",
    )
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()

    # 4. Load Dataset
    dataset = load_dataset("json", data_files=DATASET_PATH, split="train")

    # 5. Training Arguments
    training_args = TrainingArguments(
        output_dir=OUTPUT_DIR,
        per_device_train_batch_size=1,
        gradient_accumulation_steps=4,
        learning_rate=2e-4,
        logging_steps=1,
        num_train_epochs=3,
        weight_decay=0.01,
        lr_scheduler_type="cosine",
        warmup_ratio=0.03,
        fp16=True,
        save_strategy="epoch",
        optim="paged_adamw_32bit",
        report_to="none",
        seed=42,
    )

    # 6. Initialize Trainer
    trainer = SFTTrainer(
        model=model,
        train_dataset=dataset,
        dataset_text_field="messages",
        max_seq_length=512,
        tokenizer=tokenizer,
        args=training_args,
    )

    # 7. Start Training
    print("Starting fine-tuning training loop...")
    trainer.train()
    
    # Save the adapter weights separately
    print(f"Saving LoRA adapter to: {OUTPUT_DIR}")
    model.save_pretrained(OUTPUT_DIR)
    tokenizer.save_pretrained(OUTPUT_DIR)
    print("Fine-tuning completed successfully!")

if __name__ == "__main__":
    try:
        train()
    except Exception as e:
        print("\n=== Training Aborted ===")
        print(f"Could not execute training loop: {e}")
        print("Note: PyTorch CUDA or hardware requirements (bitsandbytes, GPU memory) might be missing.")
