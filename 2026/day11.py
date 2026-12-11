from functools import reduce


def executeInstruction(accumulator: int, instruction: list[str]) -> int:
  if len(instruction) > 3:
    if instruction[5] == ">" and accumulator <= int(instruction[6]):
      return accumulator
    if instruction[5] == "<" and accumulator >= int(instruction[6]):
      return accumulator

  if instruction[0] == "acc":
    return accumulator + int(instruction[2])

  return int(instruction[0]) - accumulator


instructions = list(map(lambda line: line.strip()[6:].split(" "), open("input.txt").readlines()))
print(reduce(executeInstruction, instructions, 2026))