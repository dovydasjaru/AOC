import math


def generatedStringLength(seedLength: int, step: int) -> int:
  return seedLength + (step * (1 + step)) // 2


def stepsNededForLength(seedLength: int, neededLength: int) -> int:
  return math.ceil((-1 + math.sqrt(1 + 8 * (neededLength - seedLength))) / 2)


def generatePassword(seed: str, passwordStart: int, passwordLength: int) -> str:
  generatedPassword = ""
  for i in range(passwordStart - 1, passwordStart + passwordLength - 1):
    while i >= len(seed):
      stepsBeforeI = stepsNededForLength(len(seed), i + 1) - 1
      i = stepsBeforeI + stepsBeforeI - (i - generatedStringLength(len(seed), stepsBeforeI))

    generatedPassword += seed[i]

  return generatedPassword


[seed, start, length] = map(lambda line: line.strip().split(": ")[1], open("input.txt").readlines())
start = int(start)
length = int(length)
print(generatePassword(seed, start, length))
start += 100000000000000
print(generatePassword(seed, start, length))