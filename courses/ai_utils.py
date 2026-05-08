import openai
from groq import Groq

client = Groq(api_key="")

def ask_ai(question):
    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are a helpful programming tutor. Explain clearly for students."},
                {"role": "user", "content": question}
            ],
            model="llama-3.1-8b-instant"
        )

        return chat_completion.choices[0].message.content

    except Exception as e:
        return f"AI error: {str(e)}"




def generate_summary(text_content):
    """
    Simulated AI function to summarize text.
    Replace with actual API call.
    """
    prompt = f"Summarize this lecture content in 1 page: {text_content[:2000]}"
    # response = openai.Completion.create(...)
    # return response.choices[0].text
    return "This is an AI generated summary of the uploaded content..."

def generate_quiz_from_text(text_content):
    """
    Generates a list of MCQs based on text.
    """
    # Logic to call AI API and parse JSON response to get Question, A, B, C, D, Answer
    return [
        {
            "question": "Sample AI Question?",
            "options": ["A", "B", "C", "D"],
            "answer": "A"
        }
    ]
