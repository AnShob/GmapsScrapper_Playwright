from groq import Groq
import pandas as pd

df = pd.read_csv('Hasil Scrapping Gunung Bromo.csv')

# Mengambil 15 baris awal, tengah, dan akhir dari seluruh data
data = pd.DataFrame(df['Review'])
data_sampled = pd.concat([data.head(15), data.iloc[len(data)//2 - 7: len(data)//2 + 8], data.tail(15)])
data_sampled.reset_index(drop=True, inplace=True)


# Gabungkan semua review
all_reviews = " ".join(data_sampled["Review"].tolist())
# Inisialisasi Groq dengan model summarization
API_KEY = "YOUR_GROQ_API"

client = Groq(api_key=API_KEY)

def ai(data):
    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "user",
                 "content": f"Coba buat ringkasan dari teks berikut:\n\n{data}"},
            ],
            model="llama-3.3-70b-versatile",
        )

        ai_output = chat_completion.choices[0].message.content
        return ai_output
    except Exception:
        return "Error during AI call"
    