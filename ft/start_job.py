from openai import OpenAI
client = OpenAI()

file = client.files.create(
    file=open("data/finetune/train.jsonl","rb"),
    purpose="fine-tune"
)

job = client.fine_tuning.jobs.create(
    training_file=file.id,
    model="gpt-4.1-mini",  # pick supported model
    hyperparameters={"n_epochs": 3}
)

print(job.id)
