import pandas as pd
import string
import re
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

model_path = "./model_bert_indo2"  # atau nama folder tempat kamu menyimpan model
tokenizer = AutoTokenizer.from_pretrained(model_path)
model = AutoModelForSequenceClassification.from_pretrained(model_path)


def missing_value(text):
    text['Review'].dropna(inplace=True)
    text.reset_index(drop=True, inplace=True)
    return text

def convert_emoji_to_text(emoji_input):
    emoji_meanings = {
        "😢": " sedih",
        "😍": " suka",
        "😂": " ketawa",
        "😭" : " ketawa",
        "❤️" : " suka",
        "👍" : " bagus",
        "❤" : " suka",
        "👌" : " bagus",
        "😩" : " sedih",
        "🥺" : " terharu",
        "💙" : " suka",
        "😱" : " suka",
        "🌟" : " bagus",
        "😃" : " senang",
        "🤩" : " suka",
    }

    return emoji_meanings.get(emoji_input, "Unknown emoji")

def process_text_with_emoji(text):
    processed_text = ''
    for char in text:
        if char in '😢😍😂😭❤️👍❤👌😩🥺💙😱🌟😃🤩':
            processed_text += convert_emoji_to_text(char) + ' '
        else:
            processed_text += char
    return processed_text

def filtering_text(text):
    text = text.lower()
    text = re.sub(r'https?:\/\/\S+','',text)
    text = ' '.join(re.sub("([@#][A-Za-z0-9]+)|(\w+:\/\/\S+)"," ", text).split())
    text = re.sub(r'(b\'{1,2})',"", text)
    text = re.sub('[^a-zA-Z]', ' ', text)
    text = re.sub(r'\d+', '', text)
    text = text.translate(str.maketrans("","",string.punctuation))
    text = text.replace("a href", "")
    text = text.replace("quot", "")
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def tokenize_text(text):
    encodings = tokenizer(list(text), truncation=True, padding=True, max_length=128, return_tensors='pt')
    return encodings

def predict_sentiment(encodings, texts):
    model.eval()
    with torch.no_grad():
        outputs = model(**encodings)
        logits = outputs.logits
        predictions = torch.argmax(logits, dim=1)

    label_map = {0: 'Negatif', 1: 'Positif'}
    predictions = [label_map[label.item()] for label in predictions]
    return texts, predictions

def preprocess_pipeline(text):
    text = text.astype(str)
    text = missing_value(text)
    text['Review'] = text['Review'].apply(process_text_with_emoji)
    text['Review'] = text['Review'].apply(filtering_text)
    encodings = tokenize_text(text['Review'])
    texts, predictions = predict_sentiment(encodings, text['Review'])
    return texts, predictions