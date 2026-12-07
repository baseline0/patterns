def max_profit(prices: list[int]) -> int:

    left = 0  # Buy day
    max_p = 0

    for right in range(1, len(prices)):  # Sell day
        if prices[right] > prices[left]:
            curr_profit = prices[right] - prices[left]
            max_p = max(max_p, curr_profit)
        else:
            # Found a cheaper price, so make this our new buy day
            left = right       

    return max_p

if __name__ == "__main__":

    prices = [7,1,5,3,6,4]
    # Output: 5
    # Explanation: Buy on day 2 (price = 1) and sell on day 5 (price = 6), profit = 6-1 = 5.

    # prices = [int(x) for x in input().split()]
    res = max_profit(prices)
    print(f'max profit = {res}')

