from typing import Iterable
import re
import math


def buildConnections(manual: Iterable[str]) -> dict[str, set[str]]:
  result: dict[str, set[str]] = {}
  for instruction in manual:
    [lamp, neighbours] = instruction.split("-")
    neighbours = neighbours.split(",")
    if result.get(lamp) == None:
      result[lamp] = set()

    result[lamp].update(neighbours)

    for neighbour in neighbours:
      if result.get(neighbour) == None:
        result[neighbour] = set()

      result[neighbour].update([lamp])

  for key in result:
    result[key].discard(key)

  return result


def buildMap(lamps: dict[str, set[str]]) -> list[list[str]]:
  size = int(math.sqrt(len(lamps)))
  corner = ""
  for key in lamps:
    if len(lamps[key]) == 2:
      corner = key
      break

  firstLine = [corner]
  for i in range(1, size):
    for neighbour in lamps[firstLine[i - 1]]:
      if neighbour != firstLine[i - 2] and len(lamps[neighbour]) <= 3:
        firstLine.append(neighbour)
        break

  result = [firstLine]
  for i in range(1, size):
    line = []
    for j in range(0, size):
      for neighbour in lamps[result[i - 1][j]]:
        if neighbour != result[i - 1][j - 1] and neighbour != result[i - 2][j] and neighbour != result[i - 1][(j + 1) % size]:
          line.append(neighbour)
          break

    result.append(line)

  return result


input = map(lambda line: line.strip(), open("input.txt").readlines())
lamps = buildConnections(input)
lampMap = buildMap(lamps)

print(lampMap[len(lampMap) // 2][len(lampMap[0]) // 2])