# 🎬 IMDB Movie Recommendation System Using Storylines

## 📌 Domain
Entertainment / Data Analytics / Recommender Systems

## 🛠️ Skills Takeaway From This Project
* **Web Scraping:** Selenium
* **Programming Language:** Python
* **Data Manipulation:** Pandas
* **User Interface & Web Framework:** Streamlit
* **Natural Language Processing (NLP):** NLTK (Tokenization, Stopwords Removal)
* **Machine Learning & Algorithms:** Scikit-learn (TF-IDF Vectorizer, Cosine Similarity)
* **Data Visualization:** Matplotlib, Seaborn
* **Environment:** VS Code / Python Environment

---

## 🎯 Problem Statement
This project focuses on extracting movie data from IMDb for 2024, specifically focusing on the movie name and storyline. Using Selenium, the program scrapes IMDb to collect movie names, associated storylines, and IMDb URLs. The storylines are then pre-processed and analyzed using Natural Language Processing (NLP) techniques, specifically the TF-IDF (Term Frequency-Inverse Document Frequency) Vectorizer. 

Using these methods, the project calculates Cosine Similarity to recommend similar movies based on a given storyline. The project provides an interactive user interface built with Streamlit, where users can input a movie storyline and instantly receive the top 5 recommended movies along with a visual analysis of similarity scores.

## 💼 Business Use Cases
1. **Movie Recommendation:** Users can input a custom movie storyline, and the system will suggest the top 5 most similar movies based on storyline similarity.
2. **Entertainment Suggestions:** Provides highly personalized movie recommendations based on nuanced story preferences rather than broad, generic genre classifications.

---

## 🔬 Approach Breakdown

### 1. Data Scraping & Storage
* **Data Source:** IMDb 2024 Movies page.
* **Method:** Used Selenium WebDriver to handle dynamic scrolling and pagination ("50 more" button) to extract `Movie Name`, `Storyline`, and `IMDb Link`.
* **Storage:** Cleaned and saved the extracted data into `imdb_2024_movies.csv` for data manipulation.

### 2. Data Preprocessing & NLP
* **Text Cleaning:** Removed punctuation, special characters, and converted text to lowercase.
* **Tokenization:** Tokenized the storylines using NLTK and removed standard English stop words.
* **Text Representation:** Used Scikit-Learn's `TfidfVectorizer` to convert the text into numerical vectors.

### 3. Recommendation System
* **Algorithm:** Calculated the mathematical distance between vectors using `cosine_similarity`.
* **Ranking:** Sorted the similarity scores to rank and extract the top 5 closest matching movies for any given user input.

### 4. Streamlit Interface & Visualization
* **Application:** Created an interactive Streamlit UI allowing users to input a short description or plot.
* **Visualization:** Displays the top 5 recommendations as clickable IMDb links alongside their plot summaries. Integrated a Seaborn/Matplotlib horizontal bar chart to visually compare the Cosine Similarity match percentages of the recommended movies.

---

## 🚀 Basic Workflow and Execution

### Step 1: Clone the Repository & Setup Environment
Ensure you have Python installed. Clone this public repository and install the required dependencies:
```bash
git clone https://github.com/Vibhas73/imdb_movie_recommender.git
cd imdb_movie_recommender
pip install -r requirements.txt
```

### Step 2: Run the Project
```bash
python scraper.py
python -m streamlit run app.py
```
