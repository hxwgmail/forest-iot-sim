.PHONY: help dev backend frontend check test clean

help:
	@echo "Forest IoT Sim - 林区物联网生态监测仿真系统"
	@echo ""
	@echo "开发命令："
	@echo "  make dev       - 同时启动前后端开发服务器"
	@echo "  make backend   - 只启动后端"
	@echo "  make frontend  - 只启动前端"
	@echo ""
	@echo "检查命令："
	@echo "  make check     - 完整检查（ruff + pytest + npm build）"
	@echo "  make test      - 运行后端测试"
	@echo ""
	@echo "清理："
	@echo "  make clean     - 清理缓存文件"

dev:
	@echo "🚀 启动开发环境..."
	@cd backend && source venv/bin/activate && uvicorn app.main:app --reload --port 8000 &
	@cd frontend && npm run dev &
	@echo "后端: http://localhost:8000/docs"
	@echo "前端: http://localhost:5173"
	@wait

backend:
	@cd backend && source venv/bin/activate && uvicorn app.main:app --reload --port 8000

frontend:
	@cd frontend && npm run dev

test:
	@cd backend && source venv/bin/activate && pytest tests/ -v

check:
	@echo "🔍 运行完整检查..."
	@cd backend && source venv/bin/activate && ruff check app/ tests/ && echo "✅ ruff 通过"
	@cd backend && source venv/bin/activate && pytest -q && echo "✅ pytest 通过"
	@cd frontend && npm run build && echo "✅ 前端构建通过"

clean:
	@find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	@rm -rf frontend/dist 2>/dev/null || true
	@echo "✅ 清理完成"
