import random


MAX_NUMBER=3
MAX_BET=100
MIN_BET=1

ROWS =3
COLS=3

symobolCount={
    "A":5,
    "B":4,
    "C":3,
    "D":2

}
symobolValue={
    "A":2,
    "B":4,
    "C":6,
    "D":8

}
def checkWinnings(colums,lines,bet,values):
    winnings=0
    winningLines=[]
    for line in range(lines):
        symbol=colums[0][line]
        count=0
        for colum in colums:
            symboltocheck=colum[line]
            if symbol != symboltocheck:
                break
            count+=1

        if count==len(colums):
            winnings+=values[symbol]*bet
            winningLines.append(line+1)

    return winnings,winningLines


def  getSlotMachineSpin(rows,cols,symbols):
    allSymbol=[]
    for symbol,symobolCount in symbols.items():
        for _ in range(symobolCount):
            allSymbol.append(symbol)

    columns=[]

    for _ in range(cols):
        colum=[]
        currentSymbol=allSymbol[:] # without this : if you change current the all will change and if vice versa so you make a copy
        for _ in range(rows):
            value=random.choice(currentSymbol)
            currentSymbol.remove(value)

            colum.append(value)

        columns.append(colum)


    return columns

def printSlotMachine(colums):
    for row in range(len(colums[0])):
        for i,colum in enumerate(colums):
            if i != len(colums)-1:
                print(colum[row],"|", end=" ")
            else:
                print(colum[row],end="")

        print()


def deposit():
    while True:
        amount = input("What would you like to deposit? $")

        if amount.isdigit():
            amount =int(amount)
            if amount>0:
                break
            else:
                print("Amount must be greater thatn 0.")

        else:
            print ("Please enter a number.")


    return amount


def getNumberOfLine():
    while True:
            lines = input(f"Enter the number of lines to bet on (1- {MAX_NUMBER})? ")
    
            if lines.isdigit():
                lines =int(lines)
                if 1<=lines<=MAX_NUMBER:
                    break
                else:
                    print(f"Amount must be greater that 0 and less than {MAX_NUMBER}")
    
            else:
                print ("Please enter a number.")
    
    
    return lines


def getBet():
    while True:
            amount = input("What would you like to bet? $")
    
            if amount.isdigit():
                amount =int(amount)
                if MIN_BET<=amount<=MAX_BET:
                    break
                else:
                    print(f"Amount must be between {MIN_BET} -{MAX_BET}.")
    
            else:
                print ("Please enter a number.")
    
    
    return amount

def spin(balance):
    lines=getNumberOfLine()
    while True:

        bet= getBet()
        totalBet=bet*lines

        if totalBet>balance:
            print(f"you do not have enough to bet that amount ,your current amount is {balance}")
        else:
            break

    print(f"You are batting ${bet} on {lines} lines. Total bet is equal to :${bet*lines}")


    slots=getSlotMachineSpin(ROWS,COLS,symobolCount)
    printSlotMachine(slots)
    winnings,winningLines=checkWinnings(slots,lines,bet,symobolValue)
    print(f"you won {winnings}")
    print(f"You won on lines:",*winningLines)    
    return winnings-totalBet


def main():
    balance=deposit()
    while True:
        print(f"your balnace {balance}")
        if balance<=0:
            print("you have run out of money!")
            break
        answer=input("Press enter to Play(q to quit).")
        if answer =="q":
            break
        balance+=spin(balance)

    print(f"You left with ${balance}")


main()