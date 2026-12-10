# boot-check

项目起不来，先别重装一遍。这个脚本只看三件事：该有的命令在不在、示例环境里的键填了没有、你点名的端口有没有被占。

```powershell
python boot_check.py D:\你的项目
python boot_check.py D:\你的项目 --port 3000 --port 5432
```

认这些标记：`package.json` 要 node，`requirements.txt` 或 `pyproject.toml` 要 python，`go.mod` 要 go，`Cargo.toml` 要 cargo，`composer.json` 要 php。

有 `.env.example` 或 `.env.sample` 时，对照 `.env`。缺文件、缺键、值是空的，都会列出来。不打印值本身。

只报告。不安装，不改文件，不结束进程。退出码 1 表示有缺口，0 表示这几项没看到问题。没看到问题，不代表项目一定能启动。

## 许可

MIT
