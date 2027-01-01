"""A small, constrained Qwen planner for the two supported questions."""

MODEL_ID = "Qwen/Qwen2.5-0.5B-Instruct"
REVISION = "7ae557604adf67be50417f59c2c2f167def9a775"


class QwenPlanner:
    name = MODEL_ID

    def __init__(self):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.tokenizer = AutoTokenizer.from_pretrained(MODEL_ID, revision=REVISION)
        self.model = AutoModelForCausalLM.from_pretrained(
            MODEL_ID, revision=REVISION, use_safetensors=True,
            dtype=torch.float16 if self.device == "cuda" else torch.float32,
        ).to(self.device).eval()

    def choose(self, prompt, choices):
        """Compare single-letter continuations, without parsing generated code."""
        import torch

        letters = "ABC"[:len(choices)]
        menu = "\n".join(f"{k}. {v}" for k, v in zip(letters, choices.values()))
        messages = [
            {"role": "system", "content": "Choose the best answer. Reply with one letter only."},
            {"role": "user", "content": f"{prompt}\n{menu}\nAnswer:"},
        ]
        text = self.tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        inputs = self.tokenizer(text, add_special_tokens=False, return_tensors="pt")
        tokens = [self.tokenizer.convert_tokens_to_ids(x) for x in letters]
        with torch.inference_mode():
            logits = self.model(**inputs.to(self.device)).logits[0, -1, tokens]
        return list(choices)[int(logits.argmax().item())]

    def plan(self, question):
        return self.choose(f"Which calculation does the user want?\nUser: {question}", {
            "growth": "Year-over-year revenue growth rate",
            "margin": "Net profit margin for the current year",
            "unsupported": "Neither of the above",
        })

    def next_read(self, question, missing, memory):
        return self.choose(
            f"Goal: {question}\nKnown values: {memory}\nWhich missing value should we read first?",
            {field: field.replace("_", " ") for field in missing},
        )
