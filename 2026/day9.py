from typing import Iterable


def getOrthogonalTraces(board: list[list[str]], y: int, x: int) -> tuple[str]:
  left = board[y][x - 1] if x > 0 else "#"
  right = board[y][x + 1] if x < len(board[y]) - 1 else "#"
  up = board[y - 1][x] if y > 0 else "#"
  down = board[y + 1][x] if y < len(board) - 1 else "#"

  return (left, right, up, down)


def findConnectionTracesInOrthogonal(orthogonal: tuple[str]) -> tuple[bool]:
  [left, right, up, down] = orthogonal
  left = left == "-" or left == "F" or left == "L"
  right = right == "-" or right == "7" or right == "J"
  up = up == "|" or up == "F" or up == "7"
  down = down == "|" or down == "L" or down == "J"

  return (left, right, up, down)


def findBrokenTracesInOrthogonal(orthogonal: tuple[str]) -> tuple[bool]:
  return tuple(map(lambda connection: connection == ".", orthogonal))


def convertFindToDirections(orthogonal: tuple[bool]) -> tuple[tuple[int, int]]:
  directions = ((0, -1, orthogonal[0]), (0, 1, orthogonal[1]), (-1, 0, orthogonal[2]), (1, 0, orthogonal[3]))
  return tuple(map(lambda d: (d[0], d[1]), filter(lambda check: check[2], directions)))


def getPossibleTracesFromOrthogonal(orthogonal: tuple[bool]) -> Iterable[str]:
  [left, right, up, down] = orthogonal

  if left and right:
    yield "-"
  if left and up:
    yield "J"
  if left and down:
    yield "7"
  if right and up:
    yield "L"
  if right and down:
    yield "F"
  if up and down:
    yield "|"


def deduceTrace(board: list[list[str]], y: int, x: int) -> str | None:
  orthogonal = getOrthogonalTraces(board, y, x)
  correct = findConnectionTracesInOrthogonal(orthogonal)

  if correct.count(True) == 2:
    return next(getPossibleTracesFromOrthogonal(correct))
  
  broken = findBrokenTracesInOrthogonal(orthogonal)
  combined = tuple(map(lambda c1, c2: c1 or c2, correct, broken))

  if combined.count(True) == 2:
    return next(getPossibleTracesFromOrthogonal(combined))

  return None


def possibleTraces(board: list[list[str]], coordinate: tuple[int, int]) -> Iterable[str]:
  orthogonal = getOrthogonalTraces(board, coordinate[0], coordinate[1])
  correct = findConnectionTracesInOrthogonal(orthogonal)

  if correct.count(True) > 2:
    return []
  if correct.count(True) == 2:
    return getPossibleTracesFromOrthogonal(correct)

  broken = findBrokenTracesInOrthogonal(orthogonal)

  if correct.count(True) == 1:
    possibleTraces = []
    for i in range(len(broken)):
      c = list(correct)
      c[i] = c[i] or broken[i]
      possibleTraces.extend(getPossibleTracesFromOrthogonal(c))

    return possibleTraces

  return getPossibleTracesFromOrthogonal(broken)


def deduceBoard(board: Iterable[list[str]]) -> list[list[str]]:
  board = list(board)
  for i in range(0, len(board)):
    for j in range(0, len(board[i])):
      toDeduce: list[list[int]] = [[i, j]]
      while len(toDeduce) > 0:
        [y, x] = toDeduce.pop()
        if board[y][x] != ".":
          continue

        deduced = deduceTrace(board, y ,x)
        if deduced == None:
          continue
        
        board[y][x] = deduced
        if y > 0:
          toDeduce.append([y - 1, x])
        if x > 0:
          toDeduce.append([y, x - 1])
        if y < len(board) - 1:
          toDeduce.append([y + 1, x])
        if x < len(board[y]) - 1:
          toDeduce.append([y, x + 1])

  return board


def getDirections(trace: str) -> tuple[tuple[int, int], tuple[int, int]] | None:
  match trace:
    case "|":
      return ((1, 0), (-1, 0))
    case "-":
      return ((0, 1), (0, -1))
    case "F":
      return ((0, 1), (1, 0))
    case "7":
      return ((0, -1), (1, 0))
    case "L":
      return ((0, 1), (-1, 0))
    case "J":
      return ((0, -1), (-1, 0))

  return None


def travelTrace(board: list[list[str]], current: tuple[int, int], previous: tuple[int, int]) -> tuple[tuple[int, int], tuple[int, int]]:
  start = previous
  while board[current[0]][current[1]] != "." and start != current:
    directions = getDirections(board[current[0]][current[1]])
    nextTrace = (directions[0][0] + current[0], directions[0][1] + current[1])
    if nextTrace == previous:
      nextTrace = (directions[1][0] + current[0], directions[1][1] + current[1])

    previous = current
    current = nextTrace

  return (current, previous)


def recursiveFill(board: list[list[str]], current: tuple[int, int], previous: tuple[int, int], brokenTraces: set[tuple[int, int]], fixedTraces: set[tuple[int, int, str]]) -> set[tuple[int, int, str]] | None:
  if len(brokenTraces) == len(fixedTraces):
    return fixedTraces

  if board[current[0]][current[1]] != ".":
    destination = travelTrace(board, current, previous)
    if destination[0] == previous:
      return None
    [current, previous] = destination
    if not brokenTraces.issuperset(set([current])):
      return None
  
  guesses = possibleTraces(board, current)
  for guess in guesses:
    directions = getDirections(guess)
    nextTrace = (directions[1][0] + current[0], directions[1][1] + current[1])
    if previous == nextTrace:
      nextTrace = (directions[0][0] + current[0], directions[0][1] + current[1])

    fixedTraces.add((current[0], current[1], guess))
    board[current[0]][current[1]] = guess # Figure out how to do this without modifying board
    fill = recursiveFill(board, nextTrace, current, brokenTraces, fixedTraces)
    if fill != None:
      return fixedTraces.union(fill)

    fixedTraces.remove((current[0], current[1], guess))

  board[current[0]][current[1]] = "."

  return None


def findHoleExits(board: list[list[str]], hole: set[tuple[int, int]]) -> Iterable[tuple[tuple[int, int], tuple[int, int]]] | None:
  for brokenTrace in hole:
    for direction in convertFindToDirections(findConnectionTracesInOrthogonal(getOrthogonalTraces(board, brokenTrace[0], brokenTrace[1]))):
      [broken, _] = travelTrace(board, (brokenTrace[0] + direction[0], brokenTrace[1] + direction[1]), brokenTrace)
      if not broken in hole:
        yield (brokenTrace, (brokenTrace[0] + direction[0], brokenTrace[1] + direction[1]))

  return None


def getHoleFill(board: list[list[str]], start: tuple[int, int], previous: tuple[int, int]) -> tuple[int, int, str]:
  brokenTraces = set([start])
  search = [start]
  while len(search) > 0:
    current = search.pop()
    for direction in convertFindToDirections(findBrokenTracesInOrthogonal(getOrthogonalTraces(board, current[0], current[1]))):
      brokenTrace = (direction[0] + current[0], direction[1] + current[1])
      if brokenTraces.issuperset(set([brokenTrace])):
        continue

      brokenTraces.add(brokenTrace)
      search.append(brokenTrace)

  exits = list(findHoleExits(board, brokenTraces))
  if len(exits) > 2:
    raise "Found exits > 2" # Need to fix this as I am not handling this
  if exits != None and (start, previous) not in exits:
    [start, previous] = exits[0]

  return recursiveFill(board, start, previous, brokenTraces, set())


def deduceLoopBoard(board: list[list[str]]) -> list[list[str]]:
  start = (0, 0)
  previous = (0, 0)
  current = tuple(map(lambda v1, v2: v1 + v2, getDirections(board[previous[0]][previous[1]])[0], previous))
  while current != start:
    if board[current[0]][current[1]] == ".":
      getHoleFill(board, current, previous)

    directions = getDirections(board[current[0]][current[1]])
    next = (directions[0][0] + current[0], directions[0][1] + current[1])
    if next == previous:
      next = (directions[1][0] + current[0], directions[1][1] + current[1])
    previous = current
    current = next
  
  return board


def calculatePrintTime(board: list[list[str]]) -> int:
  result = 0
  for y in range(len(board)):
    for x in range(len(board[y])):
      traceTime = 0
      match board[y][x]:
        case "|":
          traceTime = 2
        case "-":
          traceTime = 3
        case "F":
          traceTime = 5
        case "7":
          traceTime = 7
        case "L":
          traceTime = 11
        case "J":
          traceTime = 13

      result += traceTime * (1 + y + x * 1000)

  return result


input = map(lambda line: list(line.strip()), open("input.txt").readlines())
board = deduceBoard(input)
list(map(lambda line: print("".join(line)), board))
print(calculatePrintTime(board))
board[21][20] = "L"
board[8][32] = "-"
board[8][33] = "-"
board = deduceLoopBoard(board)
print()
list(map(lambda line: print("".join(line)), board))
print(calculatePrintTime(board))