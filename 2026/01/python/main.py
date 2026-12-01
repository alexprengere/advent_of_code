import sys
from collections import Counter
from functools import reduce
from operator import itemgetter, mul

ids: Counter[int] = Counter()
for line in sys.stdin:
    ids[int(line)] += 1

N = 3
most_common = ids.most_common()
print(reduce(mul, map(itemgetter(0), most_common[:N]), 1))
print(reduce(mul, map(itemgetter(0), most_common[-N:]), 1))
