import copy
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


def getPossibleTraces(board: list[list[str]], coordinate: tuple[int, int]) -> Iterable[str]:
  orthogonal = getOrthogonalTraces(board, coordinate[0], coordinate[1])
  correct = findConnectionTracesInOrthogonal(orthogonal)

  if correct.count(True) > 2:
    return
  if correct.count(True) == 2:
    yield from getPossibleTracesFromOrthogonal(correct)
    return

  broken = findBrokenTracesInOrthogonal(orthogonal)

  if correct.count(True) == 1:
    for i in range(len(broken)):
      c = list(correct)
      c[i] = c[i] or broken[i]
      yield from getPossibleTracesFromOrthogonal(c)

    return

  yield from getPossibleTracesFromOrthogonal(broken)
  return


def deduceBoard(board: list[list[str]]) -> list[list[str]]:
  board = copy.deepcopy(board)
  for i in range(0, len(board)):
    for j in range(0, len(board[i])):
      toDeduce: list[list[int]] = [[i, j]]
      while len(toDeduce) > 0:
        [y, x] = toDeduce.pop()
        if board[y][x] != ".":
          continue

        possible = getPossibleTraces(board, (y,x))
        deduced = next(possible, None)
        if deduced == None or next(possible, None) != None:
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


def tryFixBrokenTrace(board: list[list[str]], brokenTrace: tuple[int, int]) -> list[list[str]]:
  orthogonal = getOrthogonalTraces(board, brokenTrace[0], brokenTrace[1])
  goodConnections = findConnectionTracesInOrthogonal(orthogonal)
  if goodConnections.count(True) != 1:
    return board

  goodDirection = convertFindToDirections(goodConnections)[0]
  goodTrace = (brokenTrace[0] + goodDirection[0], brokenTrace[1] + goodDirection[1])

  possibleTraces = tuple(getPossibleTraces(board, brokenTrace))
  if len(possibleTraces) == 2:
    exit = travelTrace(board, goodTrace, brokenTrace)
    if abs(brokenTrace[0] - exit[0][0]) + abs(brokenTrace[1] - exit[0][1]) == 1:
      board = copy.deepcopy(board)
      board[brokenTrace[0]][brokenTrace[1]] = possibleTraces[0]
      if (exit[0][0] - brokenTrace[0], exit[0][1] - brokenTrace[1]) in getDirections(possibleTraces[0]):
        board[brokenTrace[0]][brokenTrace[1]] = possibleTraces[1]

      return board

  return board


def deduceLoopBoard(board: list[list[str]]) -> list[list[str]]:
  foundBrokenTrace = True
  while foundBrokenTrace:
    foundBrokenTrace = False
    for i in range(len(board)):
      for j in range(len(board[i])):
        if board[i][j] == ".":
          board = tryFixBrokenTrace(board, (i, j))
          foundBrokenTrace = True

    board = deduceBoard(board)
  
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


input = list(map(lambda line: list(line.strip()), open("input.txt").readlines()))
board = deduceBoard(input)
print(calculatePrintTime(board))
board = deduceLoopBoard(board)
print(calculatePrintTime(board))