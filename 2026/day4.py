import functools


def getInstructionCount(barcode: str) -> int:
  colors: dict[str, list[int]] = {}
  for i in range(len(barcode)):
    if barcode[i] == "?":
      continue
    if colors.get(barcode[i]) == None:
      colors[barcode[i]] = [i]
    else:
      colors[barcode[i]].append(i)

  if len(colors) < 2:
    return 1

  for size in range(len(colors), len(barcode)):
    builtInstruction = ["?"] * size
    suceeded = True
    for [color, indexes] in colors.items():
      for index in indexes:
        if builtInstruction[index % size] == "?":
          builtInstruction[index % size] = color
          continue
        if builtInstruction[index % size] == color:
          continue
        if builtInstruction[index % size] != color:
          suceeded = False
          break

      if not suceeded:
        break

    if suceeded:
      return size

  return len(barcode)


def addStrings(acc: str, value: str) -> str:
  return acc + value


barcodes = list(map(lambda line: line.strip(), open("input.txt").readlines()))
print(sum(map(getInstructionCount, barcodes)))
print(getInstructionCount(functools.reduce(addStrings, barcodes, "")))