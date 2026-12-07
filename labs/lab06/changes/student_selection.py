evidence = []
if len(hits) >= 1:
    evidence.append(hits[0])  # 保留第一条
    # 先确认第二条存在，且分数达标时才加入
    if len(hits) >= 2 and hits[1]["lexical_cosine"] >= 0.15:
        evidence.append(hits[1])
