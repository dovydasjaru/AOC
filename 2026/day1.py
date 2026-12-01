import functools

def countIds(ids: list[str]) -> dict[str, int]:
  counts: dict[str, int] = {}
  for id in ids:
    if (counts.get(id) == None):
      counts[id] = 1
    else:
      counts[id] += 1

  return counts


def sortByCount(ids: dict[str, int]) -> list[str]:
  items = list(ids.items())
  items.sort(key=lambda item: item[1])
  return list(map(lambda item: item[0], items))


def multiply(list: list[int]) -> int:
  return functools.reduce(lambda acc, item: acc * item, list, 1)


sortedIds = sortByCount(
  countIds(
    map(
      lambda line: line.strip(),
      open("input.txt").readlines()
    )
  )
)

print(multiply(map(int, sortedIds[-3:])))
print(multiply(map(int, sortedIds[:3])))