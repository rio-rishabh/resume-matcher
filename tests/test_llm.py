from matcher.llm import chat

def test_chat():
    messages= [
        {"role": "user", "content": "Hello, how are you?"},
        {"role": "assistant", "content": "I'm doing great, thank you for asking!"},
        {"role": "user", "content": "What is the capital of India?"},
    ]
    response = chat(messages)
    assert response is not None
    assert response.strip() != ""
    assert "New Delhi" in response
    print(response)