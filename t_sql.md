# <a id="top"></a>T-SQL 核心语法、函数、事务与高阶分析全总结

**T-SQL（Transact-SQL）是微软 SQL Server 的核心扩展语言，它在标准 SQL 基础上增加了变量、流程控制、事务管理、错误处理及丰富的内置函数。**

---

## 第一部分：基础分组、去重与表复制语法

### 1. 分组与过滤：`GROUP BY` 与 `HAVING`
* **`GROUP BY`**：按指定列将数据分组，通常配合聚合函数（`COUNT`、`SUM`、`AVG`、`MAX`、`MIN`）使用。
* **`HAVING`**：对分组聚合后的结果进行条件过滤（**区别**：`WHERE` 在分组前过滤原始行，不能用聚合函数；`HAVING` 在分组后过滤组，可以使用聚合函数）。

```sql
-- 统计每个部门的员工数和总薪资，仅筛选出总薪资超过 50000 且人数大于 3 人的部门
SELECT
    Dept,
    COUNT(*) AS EmpCount,
    SUM(Salary) AS TotalSalary
FROM Employees
WHERE Status = 'Active'          -- 1. 先过滤在职员工（分组前）
GROUP BY Dept                    -- 2. 按部门分组
HAVING SUM(Salary) > 50000       -- 3. 再过滤分组后的汇总结果（分组后）
   AND COUNT(*) > 3;
```

### 2. 结果集去重：`DISTINCT`
* **`DISTINCT`**：去除查询结果中的重复行。作用于 `SELECT` 后面**所有列**的组合；也可以放在聚合函数内部（如 `COUNT(DISTINCT Col)`）统计不重复的个数。

```sql
-- 1. 去除重复的城市与部门组合
SELECT DISTINCT City, Dept
FROM Employees;

-- 2. 统计不重复的下单用户数
SELECT COUNT(DISTINCT UserID) AS UniqueBuyerCount
FROM Orders;
```

### 3. 快速建表与数据备份：`SELECT INTO` 与 `INSERT INTO ... SELECT`
* **`SELECT INTO`（T-SQL 极常用）**：在查询的同时**自动创建一张新表**（包括表结构和数据类型），并将查询结果写入新表。常用于快速备份或生成临时表（注意：不会复制主键、索引和外键）。
* **`INSERT INTO ... SELECT`**：向**已经存在**的目标表中批量插入查询结果。

```sql
-- 1. 快速备份整张表或部分数据到新表（Orders_Backup 必须事先不存在）
SELECT *
INTO Orders_Backup
FROM Orders
WHERE OrderDate >= '2026-01-01';

-- 2. 仅复制表结构，不复制任何数据（经典技巧：WHERE 1 = 0）
SELECT *
INTO Orders_EmptyStructure
FROM Orders
WHERE 1 = 0;

-- 3. 将数据追加到已存在的表中（目标表必须事先存在）
INSERT INTO Orders_Archive (OrderID, UserID, Amount)
SELECT OrderID, UserID, Amount
FROM Orders
WHERE Status = 'Completed';
```

---

## 第二部分：T-SQL 专属查询与数据操作语法（DML / DQL）

### 1. 专属查询子句
* **`TOP (N)` / `TOP (N) PERCENT`**：限制返回的行数（类似 MySQL 的 `LIMIT`）。
  ```sql
  SELECT TOP 10 * FROM Orders ORDER BY OrderDate DESC;
  ```
* **`OFFSET ... FETCH`**：用于标准分页查询（必须配合 `ORDER BY` 使用）。
  ```sql
  SELECT * FROM Orders ORDER BY OrderDate DESC
  OFFSET 20 ROWS FETCH NEXT 10 ROWS ONLY; -- 跳过前20条，取10条
  ```
* **`WITH ... AS`（CTE 公用表表达式）**：定义临时结果集，提高复杂查询可读性，并支持递归查询。
  ```sql
  WITH SalesCTE AS (
      SELECT UserID, SUM(Amount) AS Total FROM Orders GROUP BY UserID
  )
  SELECT * FROM SalesCTE WHERE Total > 1000;
  ```

### 2. 专属数据更新与合并
* **`MERGE`**：根据源表数据，一次性对目标表执行 `INSERT`、`UPDATE` 或 `DELETE`（常用于数据同步）。
* **`OUTPUT` 子句**：在执行 `INSERT`、`UPDATE`、`DELETE` 时，直接返回受影响的数据行（常用于记录审计日志）。
  ```sql
  DELETE FROM Users
  OUTPUT DELETED.UserID, DELETED.UserName -- 返回被删除的数据
  WHERE Status = 'Inactive';
  ```

---

## 第三部分：T-SQL 高频内置函数

### 1. 空值处理函数（极高频）

| 函数 | 语法示例 | 说明 |
| :--- | :--- | :--- |
| **`ISNULL()`** | `ISNULL(Phone, '无')` | T-SQL 专属，若第一个参数为 `NULL`，则返回第二个参数。 |
| **`COALESCE()`** | `COALESCE(Tel1, Tel2, '无')` | ANSI 标准函数，返回参数列表中第一个非 `NULL` 的值。 |
| **`NULLIF()`** | `NULLIF(A, B)` | 若 `A = B` 则返回 `NULL`，否则返回 `A`（常用于避免除零错误：`X / NULLIF(Y, 0)`）。 |

### 2. 日期与时间函数

| 函数 | 说明 | 示例 |
| :--- | :--- | :--- |
| **`GETDATE()`** | 获取当前系统日期和时间 | `SELECT GETDATE()` |
| **`DATEADD()`** | 在指定日期上加上时间间隔 | `DATEADD(DAY, -7, GETDATE())`（7天前） |
| **`DATEDIFF()`** | 计算两个日期之间的差值 | `DATEDIFF(DAY, StartDate, EndDate)` |
| **`FORMAT()`** | 将日期或数字格式化为指定字符串 | `FORMAT(GETDATE(), 'yyyy-MM-dd')` |
| **`EOMONTH()`** | 返回指定日期所在月份的最后一天 | `EOMONTH(GETDATE())` |

### 3. 字符串处理函数
* **`LEN(str)`**：返回字符串长度（**注意**：会自动忽略尾部空格）。
* **`SUBSTRING(str, start, length)`**：截取子字符串（**注意**：T-SQL 索引从 `1` 开始，不是 `0`）。
* **`CHARINDEX(sub, str)`**：查找子串出现的位置（类似 `INDEXOF`，找不到返回 `0`）。
* **`STRING_AGG(col, ',')`**：多行字符串拼接（SQL Server 2017+ 支持，类似 MySQL 的 `GROUP_CONCAT`）。
* **`STRING_SPLIT(str, ',')`**：将字符串按分隔符拆分成单列表。

### 4. 类型转换与条件判断
* **`CAST(expr AS type)` / `CONVERT(type, expr, [style])`**：数据类型转换。`CONVERT` 额外支持日期样式代码（如 `112` 代表 `yyyyMMdd`）。
* **`TRY_CAST()` / `TRY_CONVERT()`**：安全转换，转换失败时返回 `NULL` 而不是直接报错。
* **`IIF(条件, 真值, 假值)`**：简化的三元条件判断（等同于单层 `CASE WHEN`）。

---

## 第四部分：编程、流程控制与事务处理（T-SQL 特色）

### 1. 变量与流程控制
```sql
-- 1. 变量声明与赋值
DECLARE @UserCount INT;
SET @UserCount = 100; -- 或 SELECT @UserCount = COUNT(*) FROM Users;

-- 2. 条件判断（循环仅支持 WHILE，没有 FOR 循环）
IF @UserCount > 50
BEGIN
    PRINT '人数达标';
END
ELSE
BEGIN
    PRINT '人数不足';
END
```

### 2. 事务处理（Transaction Management）核心语法
事务用于保证一组 SQL 操作的 **ACID** 特性（要么全部成功，要么全部失败回滚）。

* **基础控制语句**：
  * `BEGIN TRANSACTION`（或 `BEGIN TRAN`）：显式开启一个事务。
  * `COMMIT TRANSACTION`（或 `COMMIT TRAN`）：提交事务，永久保存所有修改。
  * `ROLLBACK TRANSACTION`（或 `ROLLBACK TRAN`）：回滚事务，撤销所有未提交的修改。
  * `SAVE TRANSACTION 保存点名`：在事务内部设置保存点，支持部分回滚。
  * `@@TRANCOUNT`：系统全局变量，返回当前连接的活跃事务嵌套层数（`> 0` 表示处于事务中）。

#### 生产环境标准模板：`XACT_ABORT` + `TRY...CATCH`
在 SQL Server 中，某些运行时错误默认不会自动回滚整个事务，因此强烈建议在存储过程和事务脚本开头加上 **`SET XACT_ABORT ON`**，并配合 `XACT_STATE()` 进行安全回滚：

```sql
SET XACT_ABORT ON; -- 遇到任何运行时错误自动终止并回滚事务

BEGIN TRY
    BEGIN TRANSACTION; -- 开启事务

    -- 业务操作1：A账户扣款
    UPDATE Accounts SET Balance = Balance - 500 WHERE AccountID = 'A';

    -- 可选：设置事务保存点
    SAVE TRANSACTION Step1_Done;

    -- 业务操作2：B账户加款
    UPDATE Accounts SET Balance = Balance + 500 WHERE AccountID = 'B';

    -- 全部成功，提交事务
    COMMIT TRANSACTION;
    PRINT '转账成功，事务已提交';
END TRY
BEGIN CATCH
    -- XACT_STATE() 状态说明：
    --  1：事务活跃且可提交/回滚
    -- -1：事务已损坏（不可提交，必须回滚）
    --  0：当前没有活跃事务
    IF XACT_STATE() <> 0
    BEGIN
        ROLLBACK TRANSACTION; -- 彻底回滚整个事务
        -- 若只想回滚到保存点（仅当 XACT_STATE() = 1 时可用）：
        -- ROLLBACK TRANSACTION Step1_Done; COMMIT TRANSACTION;
    END

    -- 抛出或记录详细错误信息
    SELECT
        ERROR_NUMBER() AS ErrorNumber,
        ERROR_MESSAGE() AS ErrorMessage,
        ERROR_LINE() AS ErrorLine;
END CATCH
```

### 3. 事务隔离级别（并发控制）
用于控制并发事务之间的锁行为与读一致性（SQL Server 默认级别为 `READ COMMITTED`）：

```sql
-- 1. 允许脏读（等同于在所有表上加 WITH (NOLOCK)，并发最高但可能读到未提交数据）
SET TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;

-- 2. 读已提交（SQL Server 默认级别，防止脏读，但可能出现不可重复读）
SET TRANSACTION ISOLATION LEVEL READ COMMITTED;

-- 3. 可重复读（防止脏读和不可重复读，但可能出现幻读）
SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;

-- 4. 可序列化（最高隔离级别，完全防止幻读，但锁竞争最激烈）
SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;

-- 5. 快照隔离（基于行版本控制，读写互不阻塞，需先在数据库级别开启 ALLOW_SNAPSHOT_ISOLATION）
SET TRANSACTION ISOLATION LEVEL SNAPSHOT;
```

### 4. 实用技巧
* **临时表**：以单井号 `#TempTable` 开头的是**局部临时表**（仅当前会话可见，断开自动销毁）；以双井号 `##TempTable` 开头的是**全局临时表**。
* **`NOLOCK` 提示**：`SELECT * FROM Orders WITH (NOLOCK)` 可避免读锁阻塞，提高高并发查询速度（但可能产生脏读，仅适用于统计类非严谨场景）。

---

## 第五部分：窗口函数（Window Functions）实战示例

窗口函数的核心语法是 **`函数名() OVER (PARTITION BY 分组列 ORDER BY 排序列)`**，它能在**不减少原表行数**的前提下，进行分组排名、累计计算或跨行对比。

### 1. 排名函数（分组取 Top N / 去重）
假设有一张销售表 `Sales (Dept, Employee, Amount)`，我们需要统计每个部门的销售额排名：

```sql
SELECT
    Dept,
    Employee,
    Amount,
    -- 1. 连续不重复：1, 2, 3, 4（常用于去重或精确分页）
    ROW_NUMBER() OVER (PARTITION BY Dept ORDER BY Amount DESC) AS RowNum,
    -- 2. 跳跃排名：1, 1, 3, 4（并列第1后直接跳到第3）
    RANK()       OVER (PARTITION BY Dept ORDER BY Amount DESC) AS RankNum,
    -- 3. 连续可重复：1, 1, 2, 3（并列第1后紧接着第2）
    DENSE_RANK() OVER (PARTITION BY Dept ORDER BY Amount DESC) AS DenseRankNum
FROM Sales;
```
> **高频技巧（取每组第一名）：** 将上述查询放入 `CTE` 中，外层直接写 `WHERE RowNum = 1` 即可轻松取出每个部门的销冠。

### 2. 偏移函数：`LAG` 与 `LEAD`（计算环比/同比）
假设有一张月度营收表 `MonthlyRev (YearMonth, Revenue)`，需要对比每个月与上个月的增长差额：

```sql
SELECT
    YearMonth,
    Revenue AS 本月营收,
    -- LAG(..., 1, 0)：取当前行往前数第1行的值，如果没有则返回默认值 0
    LAG(Revenue, 1, 0) OVER (ORDER BY YearMonth) AS 上月营收,
    Revenue - LAG(Revenue, 1, 0) OVER (ORDER BY YearMonth) AS 环比增长额,
    -- LEAD(..., 1)：取当前行往后数第1行的值（下月营收）
    LEAD(Revenue, 1) OVER (ORDER BY YearMonth) AS 下月营收
FROM MonthlyRev;
```

### 3. 聚合窗口函数（计算累计值与占比）
```sql
SELECT
    YearMonth,
    Revenue,
    -- 1. 累计求和（截至当前月的总营收）
    SUM(Revenue) OVER (ORDER BY YearMonth ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS 累计营收,
    -- 2. 计算单月占全年总营收的百分比
    CAST(Revenue * 100.0 / SUM(Revenue) OVER () AS DECIMAL(5, 2)) AS 营收占比百分比
FROM MonthlyRev;
```

---

## 第六部分：行转列（`PIVOT`）与 列转行（`UNPIVOT`）

### 1. 行转列：`PIVOT`（多行数据变宽表）
**场景：** 原表 `StudentScores` 按行存储每科成绩，现需将 `Subject`（科目）转为横向表头。

* **原表数据 (`StudentScores`)：**

  | StudentName | Subject | Score |
  | :--- | :--- | :--- |
  | 张三 | 语文 | 85 |
  | 张三 | 数学 | 92 |
  | 李四 | 语文 | 78 |
  | 李四 | 数学 | 88 |

* **T-SQL 实现：**
  ```sql
  SELECT StudentName, [语文], [数学], [英语]
  FROM (
      -- 子查询只保留：分组列、要转成表头的列、要聚合的值列
      SELECT StudentName, Subject, Score
      FROM StudentScores
  ) AS SourceTable
  PIVOT (
      MAX(Score) -- 必须使用聚合函数（如 MAX 或 SUM）
      FOR Subject IN ([语文], [数学], [英语]) -- 指定要变成列名的具体值
  ) AS PivotTable;
  ```
* **转换结果：**

  | StudentName | 语文 | 数学 | 英语 |
  | :--- | :--- | :--- | :--- |
  | 张三 | 85 | 92 | NULL |
  | 李四 | 78 | 88 | NULL |

### 2. 列转行：`UNPIVOT`（宽表还原为明细行）
**场景：** 将上面的横向成绩表 `WideScores (StudentName, 语文, 数学, 英语)` 重新还原为纵向明细行。

* **T-SQL 实现：**
  ```sql
  SELECT StudentName, Subject, Score
  FROM WideScores
  UNPIVOT (
      Score -- 存放原各列数值的新列名
      FOR Subject IN ([语文], [数学], [英语]) -- 存放原表头名称的新列名，及要转换的列清单
  ) AS UnpivotTable;
  ```
* **注意：** `UNPIVOT` 会**自动过滤掉值为 `NULL` 的行**（例如上面张三和李四的“英语”为 `NULL`，转换后不会出现在结果中）。

### 3. 通用替代方案：`CASE WHEN`（推荐用于多指标行转列）
当需要同时转换多个指标（例如同时展示各科“分数”和“等级”），或者不想受限于 `PIVOT` 语法时，使用 `SUM/MAX + CASE WHEN` 最为灵活：
```sql
SELECT
    StudentName,
    MAX(CASE WHEN Subject = '语文' THEN Score END) AS 语文,
    MAX(CASE WHEN Subject = '数学' THEN Score END) AS 数学,
    MAX(CASE WHEN Subject = '英语' THEN Score END) AS 英语
FROM StudentScores
GROUP BY StudentName;
```
