"""Tuần 0 - Độ tương đồng cosine bằng Python thuần.
   Vector bên dưới là ĐỒ CHƠI 2 chiều tự đặt (đồ ăn, công nghệ), không phải embedding thật.
"""
import math

WORDS = {
    "phở": (0.9, 0.1),
    "bún": (0.85, 0.15),
    "laptop": (0.05, 0.95),
    "máy tính": (0.1, 0.9),
}


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cosine_similarity(a, b):
    return dot(a, b) / (math.sqrt(dot(a, a)) * math.sqrt(dot(b, b)))


def cosine_distance(a, b):
    return 1 - cosine_similarity(a, b)


def mean_vector(vectors):
    return tuple(sum(values) / len(values) for values in zip(*vectors))


def nearest(word, n=1):
    scored = [(cosine_distance(WORDS[word], vec), other)
              for other, vec in WORDS.items() if other != word]
    return sorted(scored)[:n]


if __name__ == "__main__":
    for word in WORDS:
        distance, other = nearest(word)[0]
        print(f"Gần '{word}' nhất: '{other}' (distance {distance:.4f})")
    taste = mean_vector([WORDS["phở"], WORDS["bún"]])
    print("Vector trung bình của phở và bún:", tuple(round(x, 3) for x in taste))
