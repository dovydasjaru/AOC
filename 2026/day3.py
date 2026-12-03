
def countSquares(treeMap: list[list[bool]]) -> int:
  count = 0
  for i in range(len(treeMap)):
    for j in range(len(treeMap[i])):
      for offset in range(1, min(len(treeMap) - i - 1, len(treeMap[i]) - j - 1) + 1):
        if treeMap[i][j] and treeMap[i + offset][j] and treeMap[i][j + offset] and treeMap[i + offset][j + offset]:
          count += 1

  return count


def countSquaresWithRotation(treeMap:list[list[bool]]) -> int:
  count = 0
  for i in range(len(treeMap)):
    for j in range(len(treeMap[i])):
      for checkSize in range(1, min(len(treeMap) - i - 1, len(treeMap[i]) - j - 1) + 1):
        for rotation in range(checkSize):
          if treeMap[i][j + rotation] and treeMap[i + checkSize - rotation][j] and treeMap[i + rotation][j + checkSize] and treeMap[i + checkSize][j + checkSize - rotation]:
            count += 1

  return count


treeMap: list[list[bool]] = list(map(
  lambda line: list(map(
    lambda point: point == "#",
    line.strip()
    )),
  open("input.txt").readlines()
  ))

print(countSquares(treeMap))
print(countSquaresWithRotation(treeMap))