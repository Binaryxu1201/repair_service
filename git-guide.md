# Git 远程同步操作指南

## 概述

通过 GitHub 实现远程服务器与本地 Windows 之间的代码同步，解决跨网络传输问题。

---

## 一、远程服务器初始化 Git（一次性）

```bash
cd /home/ubuntu/source/repair_service
git init
git add .
git commit -m "init"
git remote add origin https://github.com/Binaryxu1201/repair_service.git
git push -u origin main
```

| 命令 | 作用 |
|------|------|
| `git init` | 把这个文件夹变成 Git 仓库，开始追踪文件变化 |
| `git add .` | 把所有文件加入"待提交"清单 |
| `git commit` | 正式创建版本快照（类似存档点） |
| `git remote add` | 绑定云端仓库地址 |
| `git push` | 把本地仓库上传到 GitHub |

---

## 二、创建 GitHub 仓库

1. 登录 https://github.com
2. **+** → **New repository**
3. Repository name: `repair_service`
4. **不要勾选** README（避免与本地仓库冲突）
5. 创建后复制仓库地址

**作用：** 创建一个云端存储空间，用来存放代码历史

---

## 三、生成 SSH 密钥（推荐）

```bash
# 生成密钥（一路回车，无需设置密码）
ssh-keygen -t ed25519

# 显示公钥并复制
cat ~/.ssh/id_ed25519.pub
```

**配置步骤：**
1. GitHub → 右上角头像 → **Settings**
2. 左侧 → **SSH and GPG keys**
3. **New SSH key**，粘贴公钥

**作用：** 建立安全通道，以后 push 不需要每次输入用户名密码

---

## 四、切换 SSH 方式

```bash
git remote set-url origin git@github.com:Binaryxu1201/repair_service.git
git push -u origin main
```

**作用：** 把仓库地址从 HTTPS 改成 SSH 方式

---

## 五、本地 Windows Clone

1. VSCode → `Ctrl+Shift+P`
2. 输入 `git clone`
3. 输入仓库地址：
   ```
   https://github.com/Binaryxu1201/repair_service.git
   ```
4. 选择本地保存位置

**作用：** 把云端仓库下载到本地，后续改动可以在本地编辑

---

## 六、日常迭代操作

### 推送改动（远程 → 本地）

```bash
# 远程操作
git add .
git commit -m "描述改动"
git push
```

**或 VSCode 操作：**
1. Source Control 面板
2. 点击 ✓（暂存）
3. 输入提交信息
4. Commit → Push

---

### 拉取更新（本地 → 远程）

- 点击左下角同步图标
- 或 `Ctrl+Shift+P` → `git pull`

---

## 流程图

```
远程改代码 → commit → push（上传）
    ↓
本地 pull（下载更新）

本地改代码 → commit → push
    ↓
远程 pull（下载更新）
```

Git 充当了远程和本地之间的**同步桥梁**，解决了跨网络传输的问题。

---

## 常见问题

### Q: push 报错 Authentication failed
**A:** GitHub 不再支持密码登录，需使用 Personal Access Token：
1. GitHub → Settings → Developer settings → Personal access tokens
2. Generate new token（勾选 repo）
3. push 时用户名填 GitHub 用户名，密码填 token

### Q: 不想每次输入密码
**A:** 配置 SSH 密钥（见第三步）

### Q: 换了一台电脑怎么操作
**A:** 直接 clone 仓库即可，不需要重新 init

### 特别注意很多敏感信息不要在文件里体现，否则会被拒绝。