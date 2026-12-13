---
title: Agent và LangGraph
week: 5
session: Tự đề xuất
official: no
---
**Chain** chạy các bước cố định. **Agent** để model chọn bước tiếp theo.

## Tool
```python
from langchain_core.tools import tool

@tool
def is_palindrome(text: str) -> bool:
    """Kiểm tra chuỗi có phải palindrome không."""
    s = "".join(c.lower() for c in text if c.isalnum())
    return s == s[::-1]
```
Docstring giúp agent biết khi nào dùng tool.

## ReAct nhanh
```python
from langgraph.prebuilt import create_react_agent
app = create_react_agent(llm, [is_palindrome])
print(app.invoke({"messages": [("human", "level có đối xứng không?")]})["messages"][-1].content)
```
> Từ LangChain/LangGraph 1.0, hàm này được thay bằng `langchain.agents.create_agent`.

## Tự dựng graph có memory
```python
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver

tools = [is_palindrome]
model = llm.bind_tools(tools)

def chatbot(state: MessagesState):
    return {"messages": [model.invoke(state["messages"])]}

def route(state: MessagesState):
    return "tools" if state["messages"][-1].tool_calls else END

g = StateGraph(MessagesState)
g.add_node("chatbot", chatbot)
g.add_node("tools", ToolNode(tools))
g.add_edge(START, "chatbot")
g.add_conditional_edges("chatbot", route, ["tools", END])
g.add_edge("tools", "chatbot")
app = g.compile(checkpointer=MemorySaver())
config = {"configurable": {"thread_id": "1"}}
```
Workflow bị kẹt: kiểm tra edge, điều kiện thoát và `recursion_limit`.
