# 项目上传 GitHub 操作指南

## 前提条件

- [ ] 已安装 Git（当前版本：git 2.52.0）
- [ ] 已注册 GitHub 账号
- [ ] 已配置 Git 用户信息（`git config --global user.name` / `user.email`）
- [ ] 已配置 GitHub 认证方式（HTTPS 个人令牌 或 SSH 密钥）

---

## 一、配置 Git 用户信息（首次使用需执行）

如果之前没有配置过 Git 全局用户信息：

```bash
git config --global user.name "你的 GitHub 用户名"
git config --global user.email "你的 GitHub 邮箱"
```

验证配置：

```bash
git config --global user.name
git config --global user.email
```

---

## 二、配置 GitHub 认证

### 方式 A：HTTPS + Personal Access Token（推荐）

1. 登录 GitHub → 点击头像 → **Settings** → **Developer settings** → **Personal access tokens** → **Tokens (classic)**
2. 点击 **Generate new token (classic)**
3. 勾选 `repo` 权限（完整仓库访问）
4. 生成并**保存令牌**（只显示一次）
5. 后续 push 时密码处填入令牌即可

### 方式 B：SSH 密钥

```bash
# 生成 SSH 密钥
ssh-keygen -t ed25519 -C "你的 GitHub 邮箱"

# 查看公钥内容，复制到 GitHub → Settings → SSH and GPG keys → New SSH key
cat ~/.ssh/id_ed25519.pub

# 测试连接
ssh -T git@github.com
```

---

## 三、在 GitHub 上创建仓库

1. 登录 [github.com](https://github.com)
2. 点击右上角 **+** → **New repository**
3. 填写信息：
   - **Repository name**：`course-achievement-system`（或自定义名称）
   - **Description**：课程目标达成度计算系统
   - **可见性**：选择 Public 或 Private
   - **不要勾选** Initialize with README（本地已有代码）
4. 点击 **Create repository**

---

## 四、上传前检查

### 4.1 确认 .gitignore 已配置

项目根目录已有 `.gitignore`，已排除以下内容：

| 排除项 | 说明 |
|--------|------|
| `__pycache__/`, `*.pyc` | Python 编译缓存 |
| `venv/`, `env/` | Python 虚拟环境 |
| `.env` | 环境变量（含密码等敏感信息） |
| `frontend/node_modules/` | 前端依赖（体积大） |
| `frontend/dist/` | 前端构建产物 |
| `media/`, `staticfiles/` | 媒体和静态文件 |
| `*.log` | 日志文件 |
| `.vscode/`, `.idea/` | IDE 配置 |

### 4.2 确认无敏感文件泄露

检查以下文件**不能被提交**：

- `.env` 文件（数据库密码、密钥等） — 已在 `.gitignore` 中排除
- `db.sqlite3` — 已排除
- `backend/media/` 目录 — 已排除

### 4.3 补充 .gitignore

建议在 `.gitignore` 末尾追加以下内容：

```gitignore
# Claude Code 工作目录
.claude/

# 测试缓存
backend/.pytest_cache/
.pytest_cache/
htmlcov/
.coverage
.tox/
```

---

## 五、初始化本地仓库并上传

在项目根目录 `vscode_DaCengDu/` 下依次执行：

### 5.1 初始化 Git 仓库

```bash
cd e:/VScodeProject/vscode_DaCengDu
git init
```

### 5.2 添加所有文件到暂存区

```bash
git add .
```

### 5.3 检查暂存区内容

```bash
git status
```

**重点检查**：确认 `.env`、`node_modules/`、`venv/`、`__pycache__/` 等文件**不在列表中**。如果发现敏感文件被暂存，先从暂存区移除：

```bash
git rm --cached <文件路径>
```

### 5.4 创建首次提交

```bash
git commit -m "feat: 初始化项目 - 课程目标达成度计算系统 v1.0

- 前端: Vue 3 + Element Plus + Pinia + ECharts
- 后端: Django 6.0 + DRF + MySQL + Redis
- 功能: 课程管理/成绩导入/达成度计算/报表生成/数据共享
- 部署: Docker + Nginx 配置
- 文档: 需求文档/开发说明/部署手册/启动指南/测试报告"
```

### 5.5 设置远程仓库地址

**使用 HTTPS：**

```bash
git remote add origin https://github.com/<你的用户名>/<仓库名>.git
```

**使用 SSH：**

```bash
git remote add origin git@github.com:<你的用户名>/<仓库名>.git
```

### 5.6 推送到 GitHub

```bash
# 设置默认分支名
git branch -M main

# 推送
git push -u origin main
```

首次推送使用 HTTPS 时会提示输入用户名和密码（填 Personal Access Token）。

---

## 六、验证上传结果

1. 访问 GitHub 仓库页面，确认文件列表完整
2. 检查敏感文件（`.env`、数据库文件）**不存在**于仓库中
3. 检查 `.gitignore` 文件存在且内容正确
4. 确认 README 或文档文件可正常浏览

---

## 七、后续日常操作

### 日常提交流程

```bash
# 查看变更
git status
git diff

# 暂存变更
git add <文件>        # 指定文件
git add .             # 所有变更

# 提交
git commit -m "描述本次变更内容"

# 推送
git push
```

### 提交信息规范

| 前缀 | 用途 | 示例 |
|------|------|------|
| `feat:` | 新功能 | `feat: 添加课程导入功能` |
| `fix:` | 修复 Bug | `fix: 修复成绩计算精度问题` |
| `docs:` | 文档变更 | `docs: 更新部署手册` |
| `refactor:` | 代码重构 | `refactor: 重构报表生成逻辑` |
| `test:` | 测试相关 | `test: 添加成绩模块单元测试` |
| `chore:` | 杂项 | `chore: 更新依赖版本` |

---

## 八、常见问题

### Q1: push 时提示 `fatal: 'origin' already exists`

说明已配置过远程地址，更新即可：

```bash
git remote set-url origin https://github.com/<用户名>/<仓库名>.git
```

### Q2: push 时提示认证失败（HTTP 413 或 403）

- HTTPS 方式：确认使用的是 **Personal Access Token** 而非 GitHub 密码
- Token 过期：重新生成并使用新 Token

### Q3: 不小心提交了敏感文件

```bash
# 从暂存区移除（保留本地文件）
git rm --cached <文件路径>
git commit -m "chore: 移除敏感文件"
git push
```

> 注意：如果敏感文件已经被 push 到远程，需要从 Git 历史中彻底清除，使用 `git filter-branch` 或 BFG Repo-Cleaner，并**立即更换泄露的密码/密钥**。

### Q4: 文件过大导致 push 失败

GitHub 单文件限制 100MB，仓库总大小建议不超过 1GB。如果 `node_modules/` 等大目录被误提交，确认 `.gitignore` 配置正确后：

```bash
git rm -r --cached frontend/node_modules/
git commit -m "chore: 移除 node_modules"
git push
```

---

**文档版本**: v1.0
**更新日期**: 2026-05-14
