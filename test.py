answer = []
for i in range(1, 12 + 1):
    if 12 % i == 0:
        answer.append(i)
print(answer)

answer_1 = []

for j in answer:
    count = 0
    for k in range(1, j + 1):
        if j % k == 0:
            count += 1

    if count == 2:
        answer_1.append(j)


print(answer_1)
