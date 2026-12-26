# Notes 數學筆記的 Lean 驗證

[Notes.lean](Notes.lean) 使用 Lean 4.19.0 與 mathlib v4.19.0。原稿以 [10602cf](https://github.com/letsgo0226/Notes/tree/10602cf4218fba3c46caf38552a3835583d3aff9/Notes) 為準。

## 如何讀取質數公式的證明

[原稿 1](../1) 第 15 節的指示函數在程式中寫成 `projector n ((n - 1).factorial + 1)`。證明分成四步。

1. `projector_eq` 對任意正整數 n 證明複指數平均值等於整除指示函數。若 n 整除 m，每一項都等於 1。其餘情形用等比級數求和得到 0。
2. `wilson_iff` 引用 mathlib 的 Wilson 定理。`exponential_prime` 由此證明對 n ≥ 2，原稿的平均值在質數處為 1，在合數處為 0。
3. `total_eq` 與 `exponential_count` 分別證明自然數版本與複數版本的有限和等於 π(N)。求和使用 0 至 N 的索引，前兩項定為零。
4. `first_at_rank` 與 `exponential_first` 用 IsLeast 同時證明首次達到指定計數的位置存在且最小。原稿序號 r 從 1 開始，mathlib 的索引 k 從 0 開始，因此 r = k + 1。例如 k = 0 對應第 1 個質數 2。

`log_atom` 將正整數對數的加法分解連到質數判準。另一條證明由 `defect_zero` 給出。對 n ≥ 2，所有有序因數對的對數乘積皆非負，其和為零恰好表示沒有非平凡分解。`defect_wilson` 把此判準接到 Wilson 指示函數。n = 1 的缺陷量也為零，所以不能省略下界。

## 其他選證命題

| 原稿 | Lean 定理 | 範圍 |
|---|---|---|
| [2](../2) | unique_extension | 用解析函數恆等定理證明固定連通域上的唯一性，未斷言延拓存在。 |
| [3](../3) | code_injective | 假設解碼是編碼的左逆，推出單射性。未驗證具體編解碼程式。 |
| [4](../4) | bit_bound、unique_bits | 嚴格小於 2048 bytes 的位元上限與逐位指定的賦值唯一性。未處理完整語法推導系統。 |
| [5](../5) | two_steps、even_return、always_active、never_halts | Bool 表示兩個活動狀態，none 表示停機。原符號寫回視為紙帶不變。證明適用於任意紙帶，未檢查整數解碼器或外部程式。 |

本版只處理所列命題。尚未涵蓋二項式整列判準、ζ 級數或 Gödel 編碼的完整推導。

## 重現

在已安裝 elan 的環境，從此分支的儲存庫根目錄執行以下命令。首次執行會下載 Lean、mathlib 與相依模組。

```sh
git clone --depth 1 --branch v4.19.0 https://github.com/leanprover-community/mathlib4.git mathlib
cd mathlib
lake exe cache get $(awk '/^import /{print $2}' ../Notes/Lean/Notes.lean)
lake env lean -DwarningAsError=true ../Notes/Lean/Notes.lean
```

檔尾的 `#print axioms` 逐項列出依賴。[GitHub Actions](../../.github/workflows/notes-lean.yml) 會檢查編譯結果及公理輸出。
