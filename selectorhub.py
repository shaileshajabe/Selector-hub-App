import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import subprocess
import sys
import os

# Auto-install required packages
def install(pkg):
    subprocess.check_call([sys.executable, "-m", "pip", "install", pkg], stdout=subprocess.DEVNULL)

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
except ImportError:
    print("Installing selenium...")
    install("selenium")
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options

try:
    import pyperclip
except ImportError:
    install("pyperclip")
    import pyperclip


class SelectorHub:
    def __init__(self):
        self.driver = None
        self.picking = False

        self.root = tk.Tk()
        self.root.title("SelectorHub")
        self.root.geometry("360x540")
        self.root.resizable(False, False)
        self.root.attributes("-topmost", True)
        self.root.configure(bg="#1a1a2e")

        self.build_ui()
        self.root.mainloop()

    def build_ui(self):
        root = self.root

        # Header
        hdr = tk.Frame(root, bg="#16213e", pady=8)
        hdr.pack(fill="x")
        tk.Label(hdr, text="◆ SelectorHub", fg="#e94560", bg="#16213e",
                 font=("Segoe UI", 14, "bold")).pack(side="left", padx=12)
        tk.Label(hdr, text="v1.0", fg="#555", bg="#16213e",
                 font=("Segoe UI", 9)).pack(side="right", padx=12)

        # Connect row
        conn_frame = tk.Frame(root, bg="#1a1a2e", pady=8)
        conn_frame.pack(fill="x", padx=12)
        tk.Label(conn_frame, text="Chrome Debug Port:", fg="#aaa", bg="#1a1a2e",
                 font=("Segoe UI", 9)).pack(side="left")
        self.port_var = tk.StringVar(value="9222")
        tk.Entry(conn_frame, textvariable=self.port_var, width=6,
                 bg="#0f3460", fg="#fff", insertbackground="#fff",
                 relief="flat", font=("Segoe UI", 9)).pack(side="left", padx=6)
        self.conn_btn = tk.Button(conn_frame, text="Connect", bg="#0f3460",
                                  fg="#4ecdc4", relief="flat", cursor="hand2",
                                  font=("Segoe UI", 9, "bold"),
                                  command=self.connect_browser)
        self.conn_btn.pack(side="left")

        self.conn_status = tk.Label(root, text="● Not connected",
                                    fg="#e94560", bg="#1a1a2e",
                                    font=("Segoe UI", 9))
        self.conn_status.pack(pady=(0, 4))

        # Pick button
        self.pick_btn = tk.Button(root, text="🔍  Pick Element",
                                  bg="#e94560", fg="#fff", relief="flat",
                                  font=("Segoe UI", 12, "bold"),
                                  activebackground="#ff6b6b",
                                  cursor="hand2", height=2,
                                  command=self.toggle_pick,
                                  state="disabled")
        self.pick_btn.pack(fill="x", padx=12, pady=6)

        self.hint = tk.Label(root,
                             text="Connect to Chrome first, then pick any element",
                             fg="#555", bg="#1a1a2e", font=("Segoe UI", 9),
                             wraplength=320)
        self.hint.pack(pady=(0, 8))

        # Divider
        tk.Frame(root, bg="#0f3460", height=1).pack(fill="x", padx=12)

        # Element tag display
        self.elem_label = tk.Label(root, text="", fg="#4ecdc4", bg="#0a2040",
                                   font=("Courier New", 10), wraplength=320,
                                   anchor="w", padx=8, pady=4)
        self.elem_label.pack(fill="x", padx=12, pady=(8, 4))

        # Selectors frame
        self.sel_frame = tk.Frame(root, bg="#1a1a2e")
        self.sel_frame.pack(fill="both", expand=True, padx=12, pady=4)

        # Test selector area
        tk.Frame(root, bg="#0f3460", height=1).pack(fill="x", padx=12)
        test_frame = tk.Frame(root, bg="#1a1a2e", pady=8)
        test_frame.pack(fill="x", padx=12)
        tk.Label(test_frame, text="Test Selector:", fg="#888", bg="#1a1a2e",
                 font=("Segoe UI", 9)).pack(anchor="w")
        self.test_var = tk.StringVar()
        tk.Entry(test_frame, textvariable=self.test_var, bg="#0f3460",
                 fg="#fff", insertbackground="#fff", relief="flat",
                 font=("Courier New", 9)).pack(fill="x", pady=4)
        tk.Button(test_frame, text="▶  Test on Page", bg="#4ecdc4",
                  fg="#003333", relief="flat", font=("Segoe UI", 9, "bold"),
                  cursor="hand2", command=self.test_selector).pack(fill="x")
        self.test_result = tk.Label(test_frame, text="", fg="#a29bfe",
                                    bg="#1a1a2e", font=("Segoe UI", 9))
        self.test_result.pack(anchor="w", pady=2)

        # Status bar
        self.status = tk.Label(root, text="Ready", fg="#555", bg="#16213e",
                               font=("Segoe UI", 8), anchor="w", padx=8)
        self.status.pack(fill="x", side="bottom")

    def connect_browser(self):
        port = self.port_var.get().strip()
        self.set_status(f"Connecting to Chrome on port {port}...")
        try:
            opts = Options()
            opts.add_experimental_option("debuggerAddress", f"127.0.0.1:{port}")
            self.driver = webdriver.Chrome(options=opts)
            self.conn_status.config(text="● Connected  ✓", fg="#4ecdc4")
            self.pick_btn.config(state="normal")
            self.hint.config(text="Click 'Pick Element', then click any element in Chrome")
            self.set_status(f"Connected to Chrome on port {port}")
        except Exception as e:
            self.conn_status.config(text="● Connection failed", fg="#e94560")
            messagebox.showerror("Connection Error",
                f"Could not connect to Chrome.\n\n"
                f"Make sure Chrome is running with:\n"
                f"  --remote-debugging-port={port}\n\n"
                f"Error: {e}")
            self.set_status("Connection failed.")

    def toggle_pick(self):
        if self.picking:
            self.stop_picking()
        else:
            self.start_picking()

    def start_picking(self):
        self.picking = True
        self.pick_btn.config(text="⏹  Stop Picking", bg="#4ecdc4", fg="#003333")
        self.hint.config(text="Click any element in Chrome...")
        self.set_status("Picking... click an element in Chrome")
        self.inject_picker()

    def stop_picking(self):
        self.picking = False
        self.pick_btn.config(text="🔍  Pick Element", bg="#e94560", fg="#fff")
        self.hint.config(text="Click 'Pick Element', then click any element in Chrome")
        self.set_status("Picking stopped.")
        try:
            self.driver.execute_script("window.__sh_stop && window.__sh_stop();")
        except:
            pass

    def inject_picker(self):
        js = """
        (function() {
            if (window.__sh_active) return;
            window.__sh_active = true;
            var lastEl = null;

            function hl(el, on) {
                if (!el) return;
                el.style.outline = on ? '2px solid #e94560' : '';
            }

            function onMove(e) {
                if (lastEl && lastEl !== e.target) hl(lastEl, false);
                lastEl = e.target;
                hl(lastEl, true);
            }

            function onClick(e) {
                e.preventDefault();
                e.stopPropagation();
                e.stopImmediatePropagation();
                hl(e.target, false);
                cleanup();
                window.__sh_result = getSelectors(e.target);
            }

            function getSelectors(el) {
                return {
                    tag: el.tagName.toLowerCase(),
                    id: el.id || '',
                    attrs: {
                        name: el.getAttribute('name') || '',
                        placeholder: el.getAttribute('placeholder') || '',
                        type: el.getAttribute('type') || '',
                        'data-testid': el.getAttribute('data-testid') || '',
                        'aria-label': el.getAttribute('aria-label') || '',
                        'class': (typeof el.className === 'string' ? el.className.trim() : '') || ''
                    },
                    text: (el.innerText || '').trim().substring(0, 50),
                    children: el.children.length
                };
            }

            function cleanup() {
                document.removeEventListener('mousemove', onMove, true);
                document.removeEventListener('click', onClick, true);
                document.body.style.cursor = '';
                window.__sh_active = false;
            }

            window.__sh_stop = cleanup;
            document.body.style.cursor = 'crosshair';
            document.addEventListener('mousemove', onMove, true);
            document.addEventListener('click', onClick, true);
        })();
        """
        try:
            self.driver.execute_script(js)
            t = threading.Thread(target=self.poll_result, daemon=True)
            t.start()
        except Exception as e:
            self.set_status(f"Error injecting picker: {e}")
            self.stop_picking()

    def poll_result(self):
        while self.picking:
            time.sleep(0.2)
            try:
                result = self.driver.execute_script("return window.__sh_result || null;")
                if result:
                    self.driver.execute_script("window.__sh_result = null;")
                    self.root.after(0, lambda r=result: self.show_selectors(r))
                    self.root.after(0, self.stop_picking)
                    break
            except:
                break

    def build_selectors(self, data):
        tag   = data.get('tag', 'div')
        eid   = data.get('id', '')
        attrs = data.get('attrs', {})
        text  = data.get('text', '')
        kids  = data.get('children', 1)
        selectors = []

        # Relative XPath
        if eid:
            selectors.append(("Relative XPath", f'//*[@id="{eid}"]', "xpath"))
        elif attrs.get('name'):
            selectors.append(("Relative XPath", f'//{tag}[@name="{attrs["name"]}"]', "xpath"))
        elif attrs.get('placeholder'):
            selectors.append(("Relative XPath", f'//{tag}[@placeholder="{attrs["placeholder"]}"]', "xpath"))
        elif attrs.get('aria-label'):
            selectors.append(("Relative XPath", f'//*[@aria-label="{attrs["aria-label"]}"]', "xpath"))
        elif attrs.get('data-testid'):
            selectors.append(("Relative XPath", f'//*[@data-testid="{attrs["data-testid"]}"]', "xpath"))
        elif attrs.get('type'):
            selectors.append(("Relative XPath", f'//{tag}[@type="{attrs["type"]}"]', "xpath"))
        elif text and kids == 0:
            selectors.append(("Relative XPath", f'//{tag}[normalize-space()="{text}"]', "xpath"))
        elif attrs.get('class'):
            first_cls = attrs['class'].split()[0]
            selectors.append(("Relative XPath", f'//{tag}[contains(@class,"{first_cls}")]', "xpath"))

        # CSS Selector
        if eid:
            selectors.append(("CSS Selector", f'#{eid}', "css"))
        elif attrs.get('name'):
            selectors.append(("CSS Selector", f'{tag}[name="{attrs["name"]}"]', "css"))
        elif attrs.get('placeholder'):
            selectors.append(("CSS Selector", f'{tag}[placeholder="{attrs["placeholder"]}"]', "css"))
        elif attrs.get('data-testid'):
            selectors.append(("CSS Selector", f'[data-testid="{attrs["data-testid"]}"]', "css"))
        elif attrs.get('class'):
            cls = '.'.join(attrs['class'].split())
            selectors.append(("CSS Selector", f'{tag}.{cls}', "css"))

        # Text / type XPath
        if text and kids == 0 and not any('normalize-space' in s[1] for s in selectors):
            selectors.append(("Text XPath", f'//{tag}[text()="{text}"]', "xpath"))
        elif attrs.get('type') and tag in ('input', 'button'):
            selectors.append(("Type XPath", f'//{tag}[@type="{attrs["type"]}"]', "xpath"))

        if not selectors:
            selectors.append(("Tag XPath", f'//{tag}', "xpath"))

        return selectors[:3]

    def show_selectors(self, data):
        tag = data.get('tag', '')
        eid = data.get('id', '')
        id_part = ' id="' + eid + '"' if eid else ""
        tag_str = f'<{tag}{id_part}>'

        for w in self.sel_frame.winfo_children():
            w.destroy()

        selectors = self.build_selectors(data)
        badge_colors = {"xpath": ("#e94560", "#fff"), "css": ("#f7b731", "#333")}

        for i, (label, value, stype) in enumerate(selectors):
            card = tk.Frame(self.sel_frame, bg="#0f3460",
                            highlightbackground="#1a4a8a", highlightthickness=1)
            card.pack(fill="x", pady=3)

            top = tk.Frame(card, bg="#0f3460")
            top.pack(fill="x", padx=8, pady=(6, 2))

            if i == 0:
                tk.Label(top, text="⭐ Best", bg="#4ecdc4", fg="#003333",
                         font=("Segoe UI", 8, "bold"), padx=5, pady=1).pack(side="left", padx=(0, 4))

            bc, fc = badge_colors.get(stype, ("#555", "#fff"))
            tk.Label(top, text=stype.upper(), bg=bc, fg=fc,
                     font=("Segoe UI", 8, "bold"), padx=5, pady=1).pack(side="left")
            tk.Label(top, text=label, fg="#aaa", bg="#0f3460",
                     font=("Segoe UI", 8)).pack(side="left", padx=6)

            tk.Label(card, text=value, fg="#81ecec", bg="#0f3460",
                     font=("Courier New", 9), wraplength=300,
                     justify="left", anchor="w", padx=8, pady=2).pack(fill="x")

            tk.Button(card, text="Copy", bg="#16213e", fg="#aaa", relief="flat",
                      font=("Segoe UI", 8), cursor="hand2",
                      command=lambda v=value: self.copy_selector(v)).pack(fill="x", padx=8, pady=(2, 6))

        self.set_status(f"Got {len(selectors)} selectors for <{tag}>")

    def copy_selector(self, value):
        try:
            pyperclip.copy(value)
            self.set_status(f"Copied!")
        except:
            self.root.clipboard_clear()
            self.root.clipboard_append(value)
            self.set_status("Copied to clipboard!")

    def test_selector(self):
        val = self.test_var.get().strip()
        if not val or not self.driver:
            return
        try:
            safe = val.replace("'", "\\'")
            if val.startswith('/') or val.startswith('('):
                count = self.driver.execute_script(f"""
                    var r = document.evaluate('{safe}', document, null,
                        XPathResult.ORDERED_NODE_SNAPSHOT_TYPE, null);
                    for(var i=0;i<r.snapshotLength;i++){{
                        var n=r.snapshotItem(i);
                        n.style.outline='2px solid #e94560';
                        setTimeout(function(){{n.style.outline='';}},2500);
                    }}
                    return r.snapshotLength;
                """)
            else:
                count = self.driver.execute_script(f"""
                    var nodes = document.querySelectorAll('{safe}');
                    nodes.forEach(function(n){{
                        n.style.outline='2px solid #e94560';
                        setTimeout(function(){{n.style.outline='';}},2500);
                    }});
                    return nodes.length;
                """)
            if count > 0:
                self.test_result.config(text=f"✓ {count} match(es) — highlighted on page", fg="#4ecdc4")
            else:
                self.test_result.config(text="✗ No elements matched", fg="#e94560")
        except Exception as e:
            self.test_result.config(text=f"✗ Error: {e}", fg="#e94560")

    def set_status(self, msg):
        self.status.config(text=msg)


if __name__ == "__main__":
    SelectorHub()