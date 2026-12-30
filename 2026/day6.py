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


def rotateCoordinate(coordinate: tuple[int, int], size: int) -> tuple[int, int]:
  return (coordinate[1], size - coordinate[0] - 1)


def findLamp(lampMap: list[list[str]], id: str) -> tuple[int, int]:
  for i in range(len(lampMap)):
    for j in range(len(lampMap[i])):
      if lampMap[i][j] == id:
        return (i, j)

  raise "Did not find lamp " + id


def findTranslation(translatable: list[tuple[int, int]], goal: list[int, int]) -> tuple[int, int] | None:
  matchTranslation = (goal[0][0] - translatable[0][0], goal[0][1] - translatable[0][1])
  for i in range(1, len(translatable)):
    if matchTranslation != (goal[i][0] - translatable[i][0], goal[i][1] - translatable[i][1]):
      return None

  return matchTranslation


def findRotation(rotatable: list[tuple[int, int]], goal: list[tuple[int, int]], size) -> int | None:
  rotationCount = 0
  while rotationCount < 4:
    if findTranslation(rotatable, goal) != None:
      return rotationCount

    rotatable = list(map(lambda coord: rotateCoordinate(coord, size), rotatable))

    rotationCount += 1

  return None


def findCorrectOrientation(lampMap: list[list[str]]) -> tuple[int, int]:
  goal = [(47, 30), (29, 59), (56, 35)]
  lamps = [findLamp(lampMap, "1"), findLamp(lampMap, "2"), findLamp(lampMap, "3")]
  searchLamp = findLamp(lampMap, "2026")
  size = len(lampMap)
  rotationCount = findRotation(lamps, goal, size)
  if rotationCount != None:
    for _ in range(rotationCount):
      searchLamp = rotateCoordinate(searchLamp, size)
      lamps = list(map(lambda l: rotateCoordinate(l, size), lamps))
    translation = findTranslation(lamps, goal)
    return (searchLamp[0] + translation[0], searchLamp[1] + translation[1])

  lamps = list(map(lambda l: (size - l[0], l[1]), lamps))
  searchLamp = (size - searchLamp[0], searchLamp[1])
  rotationCount = findRotation(lamps, goal, size)
  if rotationCount != None:
    for _ in range(rotationCount):
      searchLamp = rotateCoordinate(searchLamp, size)
      lamps = list(map(lambda l: rotateCoordinate(l, size), lamps))
    translation = findTranslation(lamps, goal)
    return (searchLamp[0] + translation[0], searchLamp[1] + translation[1])

  raise "Why???"


input = map(lambda line: line.strip(), open("input.txt").readlines())
lamps = buildConnections(input)
lampMap = buildMap(lamps)
answer2 = findCorrectOrientation(lampMap)

print(lampMap[len(lampMap) // 2][len(lampMap[0]) // 2])
print(f"{answer2[0]},{answer2[1]}")