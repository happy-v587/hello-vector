from heapq import nsmallest


def query(*parts):
    return nsmallest(2, (x for p in parts for x in nsmallest(2, p)))


old = [(2, "A"), (5, "B")]
active = [(1, "C")]
print("冻结前", query(old, active))
frozen, active = tuple(active), [(4, "D")]
print("构建中", query(old, frozen, active))
sealed = sorted(frozen)
print("发布后", query(old, sealed, active))
