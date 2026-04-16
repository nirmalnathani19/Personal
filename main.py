# """
# 🚀 Enhanced Code Intelligence Platform - Main API
# Complete Migration + Upgrade + General Features
# """

# import json
# import logging
# import pathlib
# import subprocess
# import time
# from typing import List, Optional
# from fastapi import FastAPI, Form, Query, HTTPException, WebSocket, UploadFile, File
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi.responses import StreamingResponse

# # Import existing agents
# from agents import (
#     Intent, ChangeStatus, LLMProvider, LLMConfig,
#     ChatResponse, ChangeSession, CodeReview, Symbol,
#     REPO_PATH, INDEX, SYMBOL_INDEX, CHANGE_SESSIONS, CONVERSATIONS,
#     DEPENDENCY_GRAPH, REVERSE_DEPS,
#     set_repo_path, get_repo_path, set_llm_config, get_llm_config,
#     build_symbol_index, build_vector_index,
#     intelligent_chat, perform_code_review, analyze_security,
#     create_change_session, apply_change_session
# )

# # Import new engines
# from migration_engine import (
#     migration_engine, MigrationSession, MigrationStatus,
#     MigrationType, MigratedFile, ConfidenceLevel
# )
# from upgrade_engine import (
#     upgrade_engine, UpgradeSession, UpgradeStatus,
#     UpgradedFile, UpgradeOpportunity
# )

# logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
# log = logging.getLogger("CodeIntelAPI")

# # ======== APP ========
# app = FastAPI(title="🚀 Code Intelligence Platform", version="14.0")
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"]
# )

# # ======== GLOBALS ========
# ROOT = pathlib.Path(__file__).resolve().parent
# REPOS_ROOT = (ROOT / "../repos").resolve()
# REPOS_ROOT.mkdir(exist_ok=True)

# # ======== LLM CONFIGURATION ========
# @app.post("/llm/configure")
# async def api_configure_llm(
#     provider: str = Form(...),
#     model: str = Form(...),
#     api_key: str = Form(""),
#     base_url: str = Form(""),
#     temperature: float = Form(0.7),
#     max_tokens: int = Form(2000)
# ):
#     """Configure the LLM provider and settings"""
#     try:
#         llm_provider = LLMProvider(provider.lower())
        
#         config = LLMConfig(
#             provider=llm_provider,
#             model=model,
#             api_key=api_key if api_key else None,
#             base_url=base_url if base_url else None,
#             temperature=temperature,
#             max_tokens=max_tokens
#         )
        
#         set_llm_config(config)
        
#         return {
#             "status": "success",
#             "message": f"LLM configured: {provider} - {model}",
#             "config": {
#                 "provider": provider,
#                 "model": model,
#                 "temperature": temperature,
#                 "max_tokens": max_tokens
#             }
#         }
#     except Exception as e:
#         log.exception("LLM configuration failed")
#         return {"status": "error", "message": str(e)}

# @app.get("/llm/config")
# async def api_get_llm_config():
#     """Get current LLM configuration"""
#     config = get_llm_config()
#     if not config:
#         return {"status": "error", "message": "No LLM configured"}
    
#     return {
#         "status": "success",
#         "config": {
#             "provider": config.provider.value,
#             "model": config.model,
#             "temperature": config.temperature,
#             "max_tokens": config.max_tokens,
#             "has_api_key": config.api_key is not None
#         }
#     }

# @app.get("/llm/providers")
# async def api_list_providers():
#     """List available LLM providers"""
#     return {
#         "status": "success",
#         "providers": [
#             {
#                 "id": "openai",
#                 "name": "OpenAI",
#                 "models": ["gpt-4", "gpt-4-turbo", "gpt-3.5-turbo"],
#                 "requires_api_key": True
#             },
#             {
#                 "id": "gemini",
#                 "name": "Google Gemini",
#                 "models": ["gemini-1.5-pro", "gemini-1.5-flash", "gemini-pro"],
#                 "requires_api_key": True
#             },
#             {
#                 "id": "deepseek",
#                 "name": "DeepSeek",
#                 "models": ["deepseek-chat", "deepseek-coder"],
#                 "requires_api_key": True
#             },
#             {
#                 "id": "claude",
#                 "name": "Anthropic Claude",
#                 "models": ["claude-3-5-sonnet-20241022", "claude-3-opus-20240229"],
#                 "requires_api_key": True
#             },
#             {
#                 "id": "ollama",
#                 "name": "Ollama (Local)",
#                 "models": ["llama3:8b", "codellama", "qwen2.5-coder"],
#                 "requires_api_key": False
#             }
#         ]
#     }

# # ======== REPOSITORY ENDPOINTS ========
# @app.post("/clone_repo/")
# async def api_clone(repo_url: str = Form(...), access_token: str = Form("")):
#     try:
#         target = REPOS_ROOT / f"repo_{int(time.time())}"
#         target.mkdir(exist_ok=True)
        
#         url = repo_url.replace("https://", f"https://{access_token}@", 1) \
#               if access_token else repo_url
#         subprocess.run(
#             ["git", "clone", url, str(target)],
#             check=True,
#             capture_output=True
#         )
        
#         set_repo_path(target)
#         build_symbol_index(target)
#         build_vector_index(target)
        
#         return {
#             "status": "success",
#             "repo_path": str(target),
#             "stats": {"symbols": len(SYMBOL_INDEX)}
#         }
#     except Exception as e:
#         log.exception("Clone failed")
#         return {"status": "error", "message": str(e)}

# @app.get("/repo/tree")
# async def api_repo_tree():
#     """Get repository file tree"""
#     repo_path = get_repo_path()
#     if not repo_path:
#         return {"status": "error", "message": "No repo loaded"}
    
#     def build_tree(path: pathlib.Path, max_depth: int = 5, current_depth: int = 0):
#         if current_depth >= max_depth:
#             return None
        
#         tree = {
#             "name": path.name,
#             "path": str(path.relative_to(repo_path)),
#             "type": "directory" if path.is_dir() else "file",
#             "children": []
#         }
        
#         if path.is_file():
#             ext = path.suffix
#             if ext in ['.py', '.js', '.ts', '.jsx', '.tsx', '.java']:
#                 file_symbols = [s for s in SYMBOL_INDEX.values() if s.file_path == str(path)]
#                 tree["symbols_count"] = len(file_symbols)
#                 tree["language"] = ext[1:]
#             return tree
        
#         if path.is_dir():
#             if path.name in ['.git', 'node_modules', '__pycache__', '.venv', 'venv', 'target']:
#                 return None
            
#             try:
#                 children = []
#                 for child in sorted(path.iterdir()):
#                     child_tree = build_tree(child, max_depth, current_depth + 1)
#                     if child_tree:
#                         children.append(child_tree)
#                 tree["children"] = children
#             except PermissionError:
#                 pass
        
#         return tree
    
#     tree = build_tree(repo_path)
#     return {"status": "success", "tree": tree}

# # ======== MIGRATION ENDPOINTS ========
# @app.post("/migration/start")
# async def api_start_migration(
#     migration_type: str = Form("java_to_python")
# ):
#     """Start a new migration session"""
#     try:
#         repo_path = get_repo_path()
#         if not repo_path:
#             raise HTTPException(400, "No repository loaded. Please clone a repo first.")
        
#         mig_type = MigrationType(migration_type)
#         session = await migration_engine.start_migration(repo_path, mig_type)
        
#         return {
#             "status": "success",
#             "session": session.dict()
#         }
#     except Exception as e:
#         log.exception("Migration start failed")
#         return {"status": "error", "message": str(e)}

# @app.post("/migration/migrate-file")
# async def api_migrate_file(
#     session_id: str = Form(...),
#     file_path: str = Form(...)
# ):
#     """Migrate a single file"""
#     try:
#         repo_path = get_repo_path()
#         if not repo_path:
#             raise HTTPException(400, "No repository loaded")
        
#         full_path = repo_path / file_path
#         if not full_path.exists():
#             raise HTTPException(404, f"File not found: {file_path}")
        
#         java_code = full_path.read_text(encoding="utf-8", errors="replace")
        
#         migrated = await migration_engine.migrate_file(session_id, full_path, java_code)
        
#         return {
#             "status": "success",
#             "migrated_file": migrated.dict()
#         }
#     except Exception as e:
#         log.exception("File migration failed")
#         return {"status": "error", "message": str(e)}

# @app.post("/migration/complete")
# async def api_complete_migration(session_id: str = Form(...)):
#     """Complete migration and generate stats"""
#     try:
#         session = await migration_engine.complete_migration(session_id)
#         return {
#             "status": "success",
#             "session": session.dict()
#         }
#     except Exception as e:
#         log.exception("Migration completion failed")
#         return {"status": "error", "message": str(e)}

# @app.get("/migration/status/{session_id}")
# async def api_migration_status(session_id: str):
#     """Get migration session status"""
#     session = migration_engine.get_session(session_id)
#     if not session:
#         raise HTTPException(404, "Migration session not found")
    
#     return {
#         "status": "success",
#         "session": session.dict()
#     }

# @app.get("/migration/list")
# async def api_list_migrations():
#     """List all migration sessions"""
#     return {
#         "status": "success",
#         "sessions": [s.dict() for s in migration_engine.sessions.values()]
#     }

# # ======== UPGRADE ENDPOINTS ========
# @app.post("/upgrade/analyze")
# async def api_analyze_upgrades(
#     target_version: str = Form("3.11")
# ):
#     """Analyze codebase for upgrade opportunities"""
#     try:
#         repo_path = get_repo_path()
#         if not repo_path:
#             raise HTTPException(400, "No repository loaded")
        
#         session = await upgrade_engine.analyze_codebase(repo_path, target_version)
        
#         return {
#             "status": "success",
#             "session": session.dict()
#         }
#     except Exception as e:
#         log.exception("Upgrade analysis failed")
#         return {"status": "error", "message": str(e)}

# @app.post("/upgrade/analyze-file")
# async def api_analyze_file_upgrades(
#     session_id: str = Form(...),
#     file_path: str = Form(...)
# ):
#     """Analyze a single file for upgrades"""
#     try:
#         repo_path = get_repo_path()
#         if not repo_path:
#             raise HTTPException(400, "No repository loaded")
        
#         full_path = repo_path / file_path
#         if not full_path.exists():
#             raise HTTPException(404, f"File not found: {file_path}")
        
#         code = full_path.read_text(encoding="utf-8", errors="replace")
        
#         upgraded_file = await upgrade_engine.analyze_file(session_id, full_path, code)
        
#         return {
#             "status": "success",
#             "upgraded_file": upgraded_file.dict()
#         }
#     except Exception as e:
#         log.exception("File upgrade analysis failed")
#         return {"status": "error", "message": str(e)}

# @app.post("/upgrade/apply")
# async def api_apply_upgrades(
#     session_id: str = Form(...),
#     file_path: str = Form(...),
#     upgrade_rules: str = Form(...)  # JSON list of rule names
# ):
#     """Apply selected upgrades to a file"""
#     try:
#         rules = json.loads(upgrade_rules)
        
#         upgraded_file = await upgrade_engine.apply_upgrades(session_id, file_path, rules)
        
#         return {
#             "status": "success",
#             "upgraded_file": upgraded_file.dict()
#         }
#     except Exception as e:
#         log.exception("Upgrade application failed")
#         return {"status": "error", "message": str(e)}

# @app.post("/upgrade/complete")
# async def api_complete_upgrades(session_id: str = Form(...)):
#     """Complete upgrade session"""
#     try:
#         session = await upgrade_engine.complete_analysis(session_id)
#         return {
#             "status": "success",
#             "session": session.dict()
#         }
#     except Exception as e:
#         log.exception("Upgrade completion failed")
#         return {"status": "error", "message": str(e)}

# @app.get("/upgrade/status/{session_id}")
# async def api_upgrade_status(session_id: str):
#     """Get upgrade session status"""
#     session = upgrade_engine.get_session(session_id)
#     if not session:
#         raise HTTPException(404, "Upgrade session not found")
    
#     return {
#         "status": "success",
#         "session": session.dict()
#     }

# @app.get("/upgrade/list")
# async def api_list_upgrades():
#     """List all upgrade sessions"""
#     return {
#         "status": "success",
#         "sessions": [s.dict() for s in upgrade_engine.sessions.values()]
#     }

# # ======== CHAT ENDPOINTS ========
# @app.post("/chat/")
# async def api_chat(query: str = Form(...), context: str = Form("")):
#     try:
#         resp = await intelligent_chat(query, context if context else None)
#         return {"status": "success", **resp.dict()}
#     except Exception as e:
#         log.exception("Chat failed")
#         return {"status": "error", "message": str(e)}

# @app.post("/chat/file")
# async def api_chat_file(file_path: str = Form(...), query: str = Form(...)):
#     """Chat specifically about a file"""
#     try:
#         file_context = f"Focus on the file: {file_path}\n"
#         file_symbols = [s for s in SYMBOL_INDEX.values() if file_path in s.file_path]
#         if file_symbols:
#             file_context += f"This file contains {len(file_symbols)} symbols.\n"
        
#         resp = await intelligent_chat(query, context=file_context)
#         return {"status": "success", **resp.dict()}
#     except Exception as e:
#         log.exception("File chat failed")
#         return {"status": "error", "message": str(e)}

# # ======== FILE ENDPOINTS ========
# @app.get("/list_files/")
# async def api_files():
#     repo_path = get_repo_path()
#     if not repo_path:
#         return {"status": "error", "message": "No repo"}
    
#     files = [
#         str(p.relative_to(repo_path))
#         for p in repo_path.rglob("*")
#         if p.is_file() and p.suffix in ['.py', '.js', '.ts', '.java'] and
#         '.git' not in p.parts
#     ]
#     return {"status": "success", "files": sorted(files)}

# @app.get("/get_file/")
# async def api_file(rel_path: str = Query(...)):
#     repo_path = get_repo_path()
#     if not repo_path:
#         raise HTTPException(400, "No repo")
    
#     fp = repo_path / rel_path
#     if not fp.exists():
#         raise HTTPException(404, "Not found")
    
#     return {"status": "success", "content": fp.read_text(errors="replace")}

# @app.get("/file/analyze")
# async def api_analyze_file(file_path: str = Query(...)):
#     """Analyze a specific file with AI"""
#     repo_path = get_repo_path()
#     if not repo_path:
#         raise HTTPException(400, "No repo loaded")
    
#     fp = repo_path / file_path
#     if not fp.exists():
#         raise HTTPException(404, "File not found")
    
#     content = fp.read_text(errors="replace")
#     file_symbols = [s for s in SYMBOL_INDEX.values() if s.file_path == str(fp)]
#     security_issues = analyze_security([file_path])
    
#     return {
#         "status": "success",
#         "file_path": file_path,
#         "content": content,
#         "lines": len(content.split('\n')),
#         "symbols": [s.dict() for s in file_symbols],
#         "security_issues": [i.dict() for i in security_issues],
#         "language": fp.suffix[1:] if fp.suffix else "unknown"
#     }

# # ======== REVIEW ENDPOINTS ========
# @app.post("/review/")
# async def api_review(file_paths: List[str] = Form(None)):
#     review = perform_code_review(file_paths)
#     return {"status": "success", **review.dict()}

# @app.post("/review/security")
# async def api_security(file_paths: List[str] = Form(None)):
#     issues = analyze_security(file_paths)
#     return {"status": "success", "issues": [i.dict() for i in issues]}

# # ======== STATS ENDPOINT ========
# @app.get("/stats/")
# async def api_stats():
#     repo_path = get_repo_path()
#     if not repo_path:
#         return {"status": "error", "message": "No repo loaded"}
    
#     return {
#         "status": "success",
#         "repo_path": str(repo_path),
#         "symbols": len(SYMBOL_INDEX),
#         "dependencies": sum(len(v) for v in DEPENDENCY_GRAPH.values()),
#         "conversations": len(CONVERSATIONS),
#         "migration_sessions": len(migration_engine.sessions),
#         "upgrade_sessions": len(upgrade_engine.sessions),
#         "avg_complexity": sum(s.complexity for s in SYMBOL_INDEX.values()) /
#                          len(SYMBOL_INDEX) if SYMBOL_INDEX else 0
#     }

# # ======== WEBSOCKET ENDPOINT ========
# @app.websocket("/ws/chat")
# async def ws_chat(websocket: WebSocket):
#     await websocket.accept()
#     try:
#         while True:
#             data = await websocket.receive_json()
#             query = data.get("query", "")
#             context = data.get("context", "")
            
#             resp = await intelligent_chat(query, context if context else None)
#             await websocket.send_json({"status": "success", **resp.dict()})
#     except:
#         pass

# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(app, host="0.0.0.0", port=8000)




"""
🚀 Enhanced Code Intelligence Platform - Main API
Complete Migration + Upgrade + General Features
"""

import json
import logging
import pathlib
import subprocess
import time
from typing import List, Optional
from fastapi import FastAPI, Form, Query, HTTPException, WebSocket, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

# Import existing agents
from app.agents import (
    Intent, ChangeStatus, LLMProvider, LLMConfig,
    ChatResponse, ChangeSession, CodeReview, Symbol,
    REPO_PATH, INDEX, SYMBOL_INDEX, CHANGE_SESSIONS, CONVERSATIONS,
    DEPENDENCY_GRAPH, REVERSE_DEPS,
    set_repo_path, get_repo_path, set_llm_config, get_llm_config,
    build_symbol_index, build_vector_index,
    intelligent_chat, perform_code_review, analyze_security,
    create_change_session, apply_change_session
)

# Import new engines
from migration_engine import (
    migration_engine, MigrationSession, MigrationStatus,
    MigrationType, MigratedFile, ConfidenceLevel
)
from upgrade_engine import (
    upgrade_engine, UpgradeSession, UpgradeStatus,
    UpgradedFile, UpgradeOpportunity
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
log = logging.getLogger("CodeIntelAPI")

# ======== PYDANTIC MODELS ========
class ReviewRequest(BaseModel):
    file_paths: Optional[List[str]] = None

# ======== APP ========
app = FastAPI(title="🚀 Code Intelligence Platform", version="14.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# ======== GLOBALS ========
ROOT = pathlib.Path(__file__).resolve().parent
REPOS_ROOT = (ROOT / "../repos").resolve()
REPOS_ROOT.mkdir(exist_ok=True)

# ======== LLM CONFIGURATION ========
@app.post("/llm/configure")
async def api_configure_llm(
    provider: str = Form(...),
    model: str = Form(...),
    api_key: str = Form(""),
    base_url: str = Form(""),
    temperature: float = Form(0.7),
    max_tokens: int = Form(2000)
):
    """Configure the LLM provider and settings"""
    try:
        llm_provider = LLMProvider(provider.lower())
        
        config = LLMConfig(
            provider=llm_provider,
            model=model,
            api_key=api_key if api_key else None,
            base_url=base_url if base_url else None,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        set_llm_config(config)
        
        return {
            "status": "success",
            "message": f"LLM configured: {provider} - {model}",
            "config": {
                "provider": provider,
                "model": model,
                "temperature": temperature,
                "max_tokens": max_tokens
            }
        }
    except Exception as e:
        log.exception("LLM configuration failed")
        return {"status": "error", "message": str(e)}

@app.get("/llm/config")
async def api_get_llm_config():
    """Get current LLM configuration"""
    config = get_llm_config()
    if not config:
        return {"status": "error", "message": "No LLM configured"}
    
    return {
        "status": "success",
        "config": {
            "provider": config.provider.value,
            "model": config.model,
            "temperature": config.temperature,
            "max_tokens": config.max_tokens,
            "has_api_key": config.api_key is not None
        }
    }

@app.get("/llm/providers")
async def api_list_providers():
    """List available LLM providers"""
    return {
        "status": "success",
        "providers": [
            {
                "id": "openai",
                "name": "OpenAI",
                "models": ["gpt-4", "gpt-4-turbo", "gpt-3.5-turbo"],
                "requires_api_key": True
            },
            {
                "id": "gemini",
                "name": "Google Gemini",
                "models": ["gemini-1.5-pro", "gemini-1.5-flash", "gemini-pro"],
                "requires_api_key": True
            },
            {
                "id": "deepseek",
                "name": "DeepSeek",
                "models": ["deepseek-chat", "deepseek-coder"],
                "requires_api_key": True
            },
            {
                "id": "claude",
                "name": "Anthropic Claude",
                "models": ["claude-3-5-sonnet-20241022", "claude-3-opus-20240229"],
                "requires_api_key": True
            },
            {
                "id": "ollama",
                "name": "Ollama (Local)",
                "models": ["llama3:8b", "codellama", "qwen2.5-coder"],
                "requires_api_key": False
            }
        ]
    }

# ======== REPOSITORY ENDPOINTS ========
@app.post("/clone_repo/")
async def api_clone(repo_url: str = Form(...), access_token: str = Form("")):
    try:
        target = REPOS_ROOT / f"repo_{int(time.time())}"
        target.mkdir(exist_ok=True)
        
        url = repo_url.replace("https://", f"https://{access_token}@", 1) \
              if access_token else repo_url
        subprocess.run(
            ["git", "clone", url, str(target)],
            check=True,
            capture_output=True
        )
        
        set_repo_path(target)
        build_symbol_index(target)
        build_vector_index(target)
        
        return {
            "status": "success",
            "repo_path": str(target),
            "stats": {"symbols": len(SYMBOL_INDEX)}
        }
    except Exception as e:
        log.exception("Clone failed")
        return {"status": "error", "message": str(e)}

@app.get("/repo/tree")
async def api_repo_tree():
    """Get repository file tree"""
    repo_path = get_repo_path()
    if not repo_path:
        return {"status": "error", "message": "No repo loaded"}
    
    def build_tree(path: pathlib.Path, max_depth: int = 5, current_depth: int = 0):
        if current_depth >= max_depth:
            return None
        
        tree = {
            "name": path.name,
            "path": str(path.relative_to(repo_path)),
            "type": "directory" if path.is_dir() else "file",
            "children": []
        }
        
        if path.is_file():
            ext = path.suffix
            if ext in ['.py', '.js', '.ts', '.jsx', '.tsx', '.java']:
                file_symbols = [s for s in SYMBOL_INDEX.values() if s.file_path == str(path)]
                tree["symbols_count"] = len(file_symbols)
                tree["language"] = ext[1:]
            return tree
        
        if path.is_dir():
            if path.name in ['.git', 'node_modules', '__pycache__', '.venv', 'venv', 'target']:
                return None
            
            try:
                children = []
                for child in sorted(path.iterdir()):
                    child_tree = build_tree(child, max_depth, current_depth + 1)
                    if child_tree:
                        children.append(child_tree)
                tree["children"] = children
            except PermissionError:
                pass
        
        return tree
    
    tree = build_tree(repo_path)
    return {"status": "success", "tree": tree}

# ======== MIGRATION ENDPOINTS ========
@app.post("/migration/start")
async def api_start_migration(
    migration_type: str = Form("java_to_python")
):
    """Start a new migration session"""
    try:
        repo_path = get_repo_path()
        if not repo_path:
            raise HTTPException(400, "No repository loaded. Please clone a repo first.")
        
        mig_type = MigrationType(migration_type)
        session = await migration_engine.start_migration(repo_path, mig_type)
        
        return {
            "status": "success",
            "session": session.dict()
        }
    except Exception as e:
        log.exception("Migration start failed")
        return {"status": "error", "message": str(e)}

@app.post("/migration/migrate-file")
async def api_migrate_file(
    session_id: str = Form(...),
    file_path: str = Form(...)
):
    """Migrate a single file"""
    try:
        repo_path = get_repo_path()
        if not repo_path:
            raise HTTPException(400, "No repository loaded")
        
        full_path = repo_path / file_path
        if not full_path.exists():
            raise HTTPException(404, f"File not found: {file_path}")
        
        java_code = full_path.read_text(encoding="utf-8", errors="replace")
        
        migrated = await migration_engine.migrate_file(session_id, full_path, java_code)
        
        return {
            "status": "success",
            "migrated_file": migrated.dict()
        }
    except Exception as e:
        log.exception("File migration failed")
        return {"status": "error", "message": str(e)}

@app.post("/migration/complete")
async def api_complete_migration(session_id: str = Form(...)):
    """Complete migration and generate stats"""
    try:
        session = await migration_engine.complete_migration(session_id)
        return {
            "status": "success",
            "session": session.dict()
        }
    except Exception as e:
        log.exception("Migration completion failed")
        return {"status": "error", "message": str(e)}

@app.get("/migration/status/{session_id}")
async def api_migration_status(session_id: str):
    """Get migration session status"""
    session = migration_engine.get_session(session_id)
    if not session:
        raise HTTPException(404, "Migration session not found")
    
    return {
        "status": "success",
        "session": session.dict()
    }

@app.get("/migration/list")
async def api_list_migrations():
    """List all migration sessions"""
    return {
        "status": "success",
        "sessions": [s.dict() for s in migration_engine.sessions.values()]
    }

# ======== UPGRADE ENDPOINTS ========
@app.post("/upgrade/analyze")
async def api_analyze_upgrades(
    target_version: str = Form("3.11")
):
    """Analyze codebase for upgrade opportunities"""
    try:
        repo_path = get_repo_path()
        if not repo_path:
            raise HTTPException(400, "No repository loaded")
        
        session = await upgrade_engine.analyze_codebase(repo_path, target_version)
        
        return {
            "status": "success",
            "session": session.dict()
        }
    except Exception as e:
        log.exception("Upgrade analysis failed")
        return {"status": "error", "message": str(e)}

@app.post("/upgrade/analyze-file")
async def api_analyze_file_upgrades(
    session_id: str = Form(...),
    file_path: str = Form(...)
):
    """Analyze a single file for upgrades"""
    try:
        repo_path = get_repo_path()
        if not repo_path:
            raise HTTPException(400, "No repository loaded")
        
        full_path = repo_path / file_path
        if not full_path.exists():
            raise HTTPException(404, f"File not found: {file_path}")
        
        code = full_path.read_text(encoding="utf-8", errors="replace")
        
        upgraded_file = await upgrade_engine.analyze_file(session_id, full_path, code)
        
        return {
            "status": "success",
            "upgraded_file": upgraded_file.dict()
        }
    except Exception as e:
        log.exception("File upgrade analysis failed")
        return {"status": "error", "message": str(e)}

@app.post("/upgrade/apply")
async def api_apply_upgrades(
    session_id: str = Form(...),
    file_path: str = Form(...),
    upgrade_rules: str = Form(...)  # JSON list of rule names
):
    """Apply selected upgrades to a file"""
    try:
        rules = json.loads(upgrade_rules)
        
        upgraded_file = await upgrade_engine.apply_upgrades(session_id, file_path, rules)
        
        return {
            "status": "success",
            "upgraded_file": upgraded_file.dict()
        }
    except Exception as e:
        log.exception("Upgrade application failed")
        return {"status": "error", "message": str(e)}

@app.post("/upgrade/complete")
async def api_complete_upgrades(session_id: str = Form(...)):
    """Complete upgrade session"""
    try:
        session = await upgrade_engine.complete_analysis(session_id)
        return {
            "status": "success",
            "session": session.dict()
        }
    except Exception as e:
        log.exception("Upgrade completion failed")
        return {"status": "error", "message": str(e)}

@app.get("/upgrade/status/{session_id}")
async def api_upgrade_status(session_id: str):
    """Get upgrade session status"""
    session = upgrade_engine.get_session(session_id)
    if not session:
        raise HTTPException(404, "Upgrade session not found")
    
    return {
        "status": "success",
        "session": session.dict()
    }

@app.get("/upgrade/list")
async def api_list_upgrades():
    """List all upgrade sessions"""
    return {
        "status": "success",
        "sessions": [s.dict() for s in upgrade_engine.sessions.values()]
    }

# ======== CHAT ENDPOINTS ========
@app.post("/chat/")
async def api_chat(query: str = Form(...), context: str = Form("")):
    try:
        resp = await intelligent_chat(query, context if context else None)
        return {"status": "success", **resp.dict()}
    except Exception as e:
        log.exception("Chat failed")
        return {"status": "error", "message": str(e)}

@app.post("/chat/file")
async def api_chat_file(file_path: str = Form(...), query: str = Form(...)):
    """Chat specifically about a file"""
    try:
        file_context = f"Focus on the file: {file_path}\n"
        file_symbols = [s for s in SYMBOL_INDEX.values() if file_path in s.file_path]
        if file_symbols:
            file_context += f"This file contains {len(file_symbols)} symbols.\n"
        
        resp = await intelligent_chat(query, context=file_context)
        return {"status": "success", **resp.dict()}
    except Exception as e:
        log.exception("File chat failed")
        return {"status": "error", "message": str(e)}

# ======== FILE ENDPOINTS ========
@app.get("/list_files/")
async def api_files():
    repo_path = get_repo_path()
    if not repo_path:
        return {"status": "error", "message": "No repo"}
    
    files = [
        str(p.relative_to(repo_path))
        for p in repo_path.rglob("*")
        if p.is_file() and p.suffix in ['.py', '.js', '.ts', '.java'] and
        '.git' not in p.parts
    ]
    return {"status": "success", "files": sorted(files)}

@app.get("/get_file/")
async def api_file(rel_path: str = Query(...)):
    repo_path = get_repo_path()
    if not repo_path:
        raise HTTPException(400, "No repo")
    
    fp = repo_path / rel_path
    if not fp.exists():
        raise HTTPException(404, "Not found")
    
    return {"status": "success", "content": fp.read_text(errors="replace")}

@app.get("/file/analyze")
async def api_analyze_file(file_path: str = Query(...)):
    """Analyze a specific file with AI"""
    repo_path = get_repo_path()
    if not repo_path:
        raise HTTPException(400, "No repo loaded")
    
    fp = repo_path / file_path
    if not fp.exists():
        raise HTTPException(404, "File not found")
    
    content = fp.read_text(errors="replace")
    file_symbols = [s for s in SYMBOL_INDEX.values() if s.file_path == str(fp)]
    security_issues = analyze_security([file_path])
    
    return {
        "status": "success",
        "file_path": file_path,
        "content": content,
        "lines": len(content.split('\n')),
        "symbols": [s.dict() for s in file_symbols],
        "security_issues": [i.dict() for i in security_issues],
        "language": fp.suffix[1:] if fp.suffix else "unknown"
    }

# ======== REVIEW ENDPOINTS (UPDATED TO USE JSON) ========
@app.post("/review/")
async def api_review(request: ReviewRequest):
    """Perform code review on specified files or entire repository"""
    try:
        review = perform_code_review(request.file_paths)
        return {"status": "success", **review.dict()}
    except Exception as e:
        log.exception("Review failed")
        return {"status": "error", "message": str(e)}

@app.post("/review/security")
async def api_security(request: ReviewRequest):
    """Perform security analysis on specified files or entire repository"""
    try:
        issues = analyze_security(request.file_paths)
        return {"status": "success", "issues": [i.dict() for i in issues]}
    except Exception as e:
        log.exception("Security analysis failed")
        return {"status": "error", "message": str(e)}

# ======== STATS ENDPOINT ========
@app.get("/stats/")
async def api_stats():
    repo_path = get_repo_path()
    if not repo_path:
        return {"status": "error", "message": "No repo loaded"}
    
    return {
        "status": "success",
        "repo_path": str(repo_path),
        "symbols": len(SYMBOL_INDEX),
        "dependencies": sum(len(v) for v in DEPENDENCY_GRAPH.values()),
        "conversations": len(CONVERSATIONS),
        "migration_sessions": len(migration_engine.sessions),
        "upgrade_sessions": len(upgrade_engine.sessions),
        "avg_complexity": sum(s.complexity for s in SYMBOL_INDEX.values()) /
                         len(SYMBOL_INDEX) if SYMBOL_INDEX else 0
    }

# ======== WEBSOCKET ENDPOINT ========
@app.websocket("/ws/chat")
async def ws_chat(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_json()
            query = data.get("query", "")
            context = data.get("context", "")
            
            resp = await intelligent_chat(query, context if context else None)
            await websocket.send_json({"status": "success", **resp.dict()})
    except:
        pass

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
