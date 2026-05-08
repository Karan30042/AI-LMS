import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from courses.models import Course


def get_course_recommendations(course_id):

    # Database se saare courses lo
    courses = Course.objects.filter(
        status='approved',
        is_deleted=False
    )

    # DataFrame banao
    data = []

    for course in courses:
        text = f"{course.title} {course.description} {course.category}"

        data.append({
            "id": course.id,
            "title": course.title,
            "text": text
        })

    df = pd.DataFrame(data)

    if df.empty:
        return []

    # TF-IDF vectorizer
    tfidf = TfidfVectorizer(stop_words='english')

    tfidf_matrix = tfidf.fit_transform(df["text"])

    # Cosine similarity calculate
    cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)

    # Course index find
    try:
        idx = df.index[df["id"] == course_id][0]
    except IndexError:
        return []

    similarity_scores = list(enumerate(cosine_sim[idx]))

    similarity_scores = sorted(
        similarity_scores,
        key=lambda x: x[1],
        reverse=True
    )

    similarity_scores = similarity_scores[1:4]

    course_indices = [i[0] for i in similarity_scores]

    recommended_ids = df.iloc[course_indices]["id"].tolist()

    return Course.objects.filter(id__in=recommended_ids)