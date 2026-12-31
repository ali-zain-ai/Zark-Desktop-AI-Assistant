# Desktop control research

Zark already includes Windows UI Automation through its `desktop_elements`, `desktop_click`, `desktop_type`, and `desktop_keys` tools. The desktop instructions now ask it to inspect the current window first, use numbered control IDs, check the result after acting, and use visual targeting only when no accessible control is available.

## GitHub projects reviewed

- [Windows-MCP](https://github.com/CursorTouch/Windows-MCP) offers a separate Windows computer use MCP server. Its current release requires Python 3.14 or newer. Zark supports Python 3.11–3.13, so adding it would introduce another runtime and duplicate Zark's existing control tools.
- [pywinauto](https://github.com/pywinauto/pywinauto) provides Windows GUI automation and wait helpers. It is useful as a future source of ideas for waiting on slow controls.
- [OpenSkydive](https://github.com/openskydive/skydive) describes a local computer use agent. Its repository currently presents planned architecture and work in progress, so it is not an established Windows skill package to drop into Zark.

## Current behavior

The existing tool path remains active. Zark uses accessible controls when possible and can fall back to screen-based targeting. The model has explicit instructions to verify the visible result. This keeps the Windows install within its current Python environment and avoids an extra agent service.

