from functools import reduce
import math


def executeInstruction(accumulator: int, instruction: list[str]) -> int:
  if len(instruction) > 3:
    if instruction[5] == ">" and accumulator <= int(instruction[6]):
      return accumulator
    if instruction[5] == "<" and accumulator >= int(instruction[6]):
      return accumulator

  if instruction[0] == "acc":
    return accumulator + int(instruction[2])

  return int(instruction[0]) - accumulator


def fixRanges(ranges: list[tuple[int, int, int]]) -> list[tuple[int, int, int]]:
  return list(map(lambda r: (min(r[0], r[1]), max(r[0], r[1]), r[2]), ranges))


def splitRangeBy(rangeToSplit: tuple[int, int, int], byRange: tuple[int, int, int]) -> list[tuple[int, int, int]]:
  if rangeToSplit[0] == byRange[0] and rangeToSplit[1] == byRange[1]:
    return [rangeToSplit]

  if byRange[0] <= rangeToSplit[0] and rangeToSplit[0] <= byRange[1] and rangeToSplit[1] > byRange[1]:
    return [(rangeToSplit[0], byRange[1], rangeToSplit[2]), (byRange[1] + 1, rangeToSplit[1], rangeToSplit[2])]

  if byRange[0] <= rangeToSplit[1] and rangeToSplit[1] <= byRange[1] and rangeToSplit[0] < byRange[0]:
    return [(rangeToSplit[0], byRange[0] - 1, rangeToSplit[2]), (byRange[0], rangeToSplit[1], rangeToSplit[2])]

  if rangeToSplit[0] < byRange[0] and byRange[1] < rangeToSplit[1]:
    return [(rangeToSplit[0], byRange[0] - 1, rangeToSplit[2]), (byRange[0], byRange[1], rangeToSplit[2]), (byRange[1] + 1, rangeToSplit[1], rangeToSplit[2])]

  return [rangeToSplit]


def divideRanges(ranges: list[tuple[int, int, int]]) -> list[tuple[int, int, int]]:
  result = []
  for i in range(len(ranges)):
    intermediate = [ranges[i]]
    for j in range(i + 1, len(ranges)):
      previous = intermediate
      intermediate = []
      for x in range(len(previous)):
        intermediate.extend(splitRangeBy(previous[x], ranges[j]))

    for j in range(len(result)):
      previous = intermediate
      intermediate = []
      for x in range(len(previous)):
        intermediate.extend(splitRangeBy(previous[x], result[j]))

    result.extend(intermediate)

  return result


def combineRanges(ranges: list[tuple[int, int, int]]) -> list[tuple[int, int, int]]:
  result = []
  for i in range(len(ranges)):
    isCombined = False
    for resultRange in result:
      if resultRange[0] == ranges[i][0] and resultRange[1] == ranges[i][1]:
        isCombined = True
        break

    if isCombined:
      continue

    combined = ranges[i]
    for j in range(i + 1, len(ranges)):
      if combined[0] == ranges[j][0] and combined[1] == ranges[j][1]:
        combined = (combined[0], combined[1], combined[2] + ranges[j][2])

    result.append(combined)

  return result


def executeInstructionForAll(accumulator: list[tuple[int, int, int]], instruction: list[str]) -> list[tuple[int, int, int]]:
  executedRanges = []
  for acc in accumulator:
    toExecute = [acc]
    if len(instruction) > 3:
      valueCheck = int(instruction[6])
      if (acc[0] < valueCheck and valueCheck < acc[1]) or (acc[0] == valueCheck and valueCheck < acc[1] and instruction[5] == ">") or (acc[0] < valueCheck and valueCheck == acc[1] and instruction[5] == "<"):
        if instruction[5] == "<":
          toExecute = [(acc[0], valueCheck - 1, acc[2]), (valueCheck, acc[1], acc[2])]
        else:
          toExecute = [(acc[0], valueCheck, acc[2]), (valueCheck + 1, acc[1], acc[2])]

    executedRanges.extend(list(map(lambda r: (executeInstruction(r[0], instruction), executeInstruction(r[1], instruction), r[2]), toExecute)))

  fixedRanges = fixRanges(executedRanges)
  dividedRanges = divideRanges(fixedRanges)
  return combineRanges(dividedRanges)


instructions = list(map(lambda line: line.strip()[6:].split(" "), open("input.txt").readlines()))
print(reduce(executeInstruction, instructions, 2026))
print(reduce(
  lambda acc, x: acc + x[0],
  filter(
    lambda x: x[0] == 2026 or x[1] == 2026,
    reduce(executeInstructionForAll, instructions, [(-math.inf, math.inf, 1)])),
  0))