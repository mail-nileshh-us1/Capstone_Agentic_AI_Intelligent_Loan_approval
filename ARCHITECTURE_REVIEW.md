# Architectural Review - Critical Issues

## 1. Agent Responsibilities
**CRITICAL:** Agents have tight coupling to MCP functions without error context propagation. Silent failures in `financial_risk_agent.py` mask root causes.

**Fix:** Add error context chaining to all agent-to-MCP calls. Return explicit error states instead of None/empty results.

---

## 2. LangGraph Orchestration
**CRITICAL:** Workflow has no error recovery. Single agent failure halts entire graph execution. No parallel processing paths.

**Fix:** 
- Add conditional edges for error states
- Implement parallel risk assessment and profile analysis
- Add retry nodes with exponential backoff

---

## 3. MCP Integration
**CRITICAL:** MCP "servers" are Python functions, not actual HTTP MCP servers. No client-side connection, defeating distributed architecture.

**Fix:** 
- Implement actual FastMCP HTTP endpoints
- Add MCP client connection in agents
- Add MCP service discovery/registration

---

## 4. SQLAlchemy Implementation
**CRITICAL:** No connection pool tuning for concurrent agent requests. Default pool_size=20 insufficient for 4+ agents running parallel.

**Fix:** Increase `pool_size=50, max_overflow=100` in db.py for multi-agent concurrency.

---

## 5. MySQL Integration
**CRITICAL:** No automatic retry logic. No query timeout. Connection failures cascade to workflow failure.

**Fix:**
- Add `connect_args={"read_timeout": 30, "write_timeout": 30}`
- Implement exponential backoff retry decorator
- Add circuit breaker pattern for database layer

---

## 6. FastAPI Correctness
**CRITICAL:** Synchronous database operations in async endpoint. Blocks event loop during query execution.

**Fix:** Replace `get_db()` generator with async session factory. Use `async with` for all database operations.

---

## 7. Streamlit Integration
**CRITICAL:** No request deduplication. Identical form submissions trigger multiple API calls (race condition on UI side).

**Fix:** Add `@st.cache_data` with TTL for API responses. Implement form submission debouncing.

---

## 8. Logging
**CRITICAL:** No correlation IDs across multi-step workflow. Cannot trace request through 4 agents to root cause failures.

**Fix:** Generate UUID per request, inject into all logs via contextvars. Include in LangGraph state.

---

## 9. Error Handling
**CRITICAL:** `financial_risk_agent.py` line 115-117 silently catches all exceptions. Errors disappear from audit trail.

**Fix:** Never catch and discard exceptions. Either propagate or log explicitly with full context.

---

## 10. Explainability
**CRITICAL:** Claude output from `generate_explanation()` is used raw without validation. Truncation at 150 words removes critical context without indication.

**Fix:**
- Add output validation against schema
- Add "..." only if intentional truncation, not silent
- Return confidence score alongside explanation

---

## Summary
**3 Blocking Issues:**
1. MCP not actually distributed (defeats architecture)
2. Async/sync database mismatch (blocks FastAPI)
3. Silent failures in agents (data loss)

**All others prevent production readiness.**

---

**Review Date:** 2024-07-02  
**Reviewed By:** Principal Architect  
**Status:** Critical Issues Identified
