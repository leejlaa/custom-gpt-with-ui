from openai import OpenAI
import os, json

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def assign_roles_llm(transcript):
    transcript_text = "\n".join(
        [f"{t['speaker']}: {t['text']}" for t in transcript]
    )

    prompt = f"""
    You are analyzing a police interview transcript.
    Task:
    - Each speaker must be labeled as either "Officer" or "Suspect".
    - Keep the same speaker IDs (SPEAKER_0, SPEAKER_1, etc.).
    - Return JSON mapping speakers to roles.

    Transcript:
    {transcript_text}
    """

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    mapping_str = response.choices[0].message.content.strip()
    mapping = json.loads(mapping_str)

    for turn in transcript:
        speaker = turn["speaker"]
        turn["role"] = mapping.get(speaker, "Unknown")

    return transcript
