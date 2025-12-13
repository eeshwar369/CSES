def count_paths():
    MOD = 10**9 + 7
    
    n = int(input())
    grid = [input().strip() for _ in range(n)]
    
    # dp[i][j] = number of ways to reach (i, j)
    dp = [[0] * n for _ in range(n)]
    
    # starting cell
    if grid[0][0] == '.':
        dp[0][0] = 1
    
    for i in range(n):
        for j in range(n):
            if grid[i][j] == '*':
                dp[i][j] = 0
                continue
            
            if i > 0:
                dp[i][j] = (dp[i][j] + dp[i - 1][j]) % MOD
            if j > 0:
                dp[i][j] = (dp[i][j] + dp[i][j - 1]) % MOD
    
    print(dp[n - 1][n - 1] % MOD)
if __name__ == "__main__":
    count_paths()