import streamlit as st
import pandas as pd
import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.ticker as mtick

# --- Download NLTK Data (only runs once) ---
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt_tab')

# --- 1. Data Loading & Caching ---
@st.cache_data
def load_data():
    try:
        df = pd.DataFrame(pd.read_csv("imdb_2024_movies.csv"))
        # Drop duplicates based on Movie Name and drop any rows with missing storylines
        df = df.dropna(subset=['Storyline']).drop_duplicates(subset=['Movie Name'])
        return df
    except FileNotFoundError:
        st.error("Dataset not found. Please run scraper.py first.")
        return None

# --- 2. NLP Preprocessing ---
def clean_text(text):
    # Remove punctuation and special characters using regex
    text = re.sub(r'[^a-zA-Z\s]', '', text)
    # Convert to lowercase
    text = text.lower()
    
    # Tokenize the story text for further analysis
    tokens = word_tokenize(text)
    
    # Remove stopwords
    stop_words = set(stopwords.words('english'))
    cleaned_tokens = [word for word in tokens if word not in stop_words]
    
    return ' '.join(cleaned_tokens)

# --- 3. Recommendation Logic ---
def get_recommendations(user_input, df):
    # Clean user input and dataset storylines
    cleaned_input = clean_text(user_input)
    cleaned_storylines = df['Storyline'].apply(clean_text).tolist()
    
    # Initialize TF-IDF Vectorizer to convert text into numerical vectors
    vectorizer = TfidfVectorizer()
    
    # Fit on the dataset storylines and transform both dataset and user input
    tfidf_matrix = vectorizer.fit_transform(cleaned_storylines)
    user_tfidf = vectorizer.transform([cleaned_input])
    
    # Calculate Cosine Similarity to find the most similar movies
    cosine_sim = cosine_similarity(user_tfidf, tfidf_matrix).flatten()
    
    # Rank the movies based on similarity scores (Get top 5 indices in descending order)
    top_5_indices = cosine_sim.argsort()[-5:][::-1]
    
    # Retrieve recommended movies
    recommendations = df.iloc[top_5_indices].copy()
    recommendations['Similarity Score'] = cosine_sim[top_5_indices]
    
    return recommendations

# --- 4. Streamlit UI ---
def main():
    # Set up the Streamlit interface
    st.set_page_config(page_title="Movie Recommender", layout="centered")
    st.title("🎬 IMDB Movie Recommendation System")
    st.write("Find your next watch based on the kind of story you want to see!")
    
    df = load_data()
    
    if df is not None:
        # Create an interactive form for user input
        with st.form("recommendation_form"):
            user_storyline = st.text_area(
                "Enter a movie storyline (a short description or plot):",
                placeholder="e.g., A young wizard begins his journey at a magical school where he makes friends and enemies...",
                height=150
            )
            submit_button = st.form_submit_button("Get Recommendations")
            
        if submit_button:
            if user_storyline.strip() == "":
                st.warning("Please enter a storyline to get recommendations.")
            else:
                with st.spinner("Analyzing storyline and calculating similarity scores..."):
                    recommendations = get_recommendations(user_storyline, df)
                    
                    st.subheader("Top 5 Recommended Movies:")
                    
                    # Display the top 5 recommended movies as a list with names and storylines
                    for index, row in recommendations.iterrows():
                        with st.container():
                            movie_name = row['Movie Name']
                            # Provide fallback if scraper didn't grab the link
                            movie_link = row.get('IMDb Link', '#') 
                            
                            # Clickable title linking to IMDb
                            st.markdown(f"### [{movie_name}]({movie_link})")
                            st.write(f"**Storyline:** {row['Storyline']}")
                            st.caption(f"Similarity Match: {row['Similarity Score']:.2%}")
                            st.divider()
                            
                    # --- Visualization using Matplotlib and Seaborn ---
                    st.subheader("Similarity Score Analysis")
                    
                    # Create a bar chart
                    fig, ax = plt.subplots(figsize=(8, 4))
                    
                    # Reverse the order so the highest score is at the top of the horizontal bar chart
                    plot_data = recommendations.iloc[::-1] 
                    
                    sns.barplot(
                        x='Similarity Score', 
                        y='Movie Name', 
                        data=plot_data, 
                        palette='viridis', 
                        ax=ax
                    )
                    
                    # Format the chart
                    ax.set_title('How well these movies match your storyline', fontsize=12)
                    ax.set_xlabel('Cosine Similarity Score', fontsize=10)
                    ax.set_ylabel('') # Hide the y-axis label 
                    
                    # Format x-axis as percentages
                    ax.xaxis.set_major_formatter(mtick.PercentFormatter(1.0))
                    
                    # Display the plot in Streamlit
                    st.pyplot(fig)

if __name__ == "__main__":
    main()