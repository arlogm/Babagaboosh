from elevenlabs import voices

for v in voices():
    print(v.voice_id, v.name, v.category)
