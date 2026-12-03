"""Anno Mod Comment Explorer v0.1 — Tk desktop interface."""
import queue
import threading
import webbrowser
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from explorer import API, Cancelled, Demo, GAMES, Problem, catalog, get_rows, period, preset, save_csv, visible
from language import COLUMNS, LANGUAGES, TEXT


class App:
    def __init__(self, root):
        self.root = root
        root.title('Anno Mod Comment Explorer v0.1  |  mod.io')
        root.geometry('1060x760')
        self.frame = ttk.Frame(root, padding=10)
        self.frame.pack(fill='both', expand=True)
        for col in (1, 3):
            self.frame.columnconfigure(col, weight=1)
        for row in (10, 12):
            self.frame.rowconfigure(row, weight=1)
        self.lang = tk.StringVar(value=LANGUAGES[0])
        self.game = tk.StringVar(value=next(iter(GAMES)))
        self.author, self.base, self.key, self.keyword = [tk.StringVar() for _ in range(4)]
        self.demo = tk.BooleanVar()
        self.hide, self.include = tk.BooleanVar(value=True), tk.BooleanVar(value=True)
        self.start, self.end = [tk.StringVar(value=x) for x in preset(7)]
        self.labels, self.inputs = [], []
        self.events, self.stop = queue.Queue(), threading.Event()
        self.busy = False
        self.mods, self.rows, self.shown = [], [], []
        self.status_key, self.status_args = 'ready', ()
        self.label('language', 0, 0)
        self.combo(self.lang, LANGUAGES, 0, 1, self.translate)
        self.check('demo', self.demo, 0, 2, self.mode)
        self.label('game', 1, 0)
        self.inputs.append(self.combo(self.game, tuple(GAMES), 1, 1))
        self.entry('author_label', self.author, 1, 2)
        self.base_entry = self.entry('api_path', self.base, 2, 0)
        self.key_entry = self.entry('api_key', self.key, 2, 2, '*')
        self.list_button = self.button('list', self.frame, self.load, 3, 0)
        self.access = self.button('access', self.frame, lambda: webbrowser.open('https://mod.io/me/access'), 3, 1)
        self.label('mod', 3, 2)
        self.mod_box = self.combo(None, (), 3, 3)
        self.entry('start', self.start, 4, 0)
        self.entry('end', self.end, 4, 2)
        bar = self.bar(5)
        for col, n in enumerate((7, 30, 90)):
            self.button('days', bar, lambda n=n: self.set_days(n), 0, col, (n,))
        self.search_button = self.button('search', bar, self.search, 0, 3)
        self.cancel = self.button('cancel', bar, self.stop.set, 0, 4)
        self.check('hide', self.hide, 6, 0, self.refresh)
        self.check('include', self.include, 6, 2, self.refresh)
        self.entry('keyword', self.keyword, 7, 0, locked=False)
        self.tree = ttk.Treeview(self.frame, columns=('date', 'MOD', 'poster', 'body'),
                                 show='headings', height=8, selectmode='browse')
        self.tree.grid(row=10, column=0, columnspan=4, sticky='nsew')
        for col, width in zip(self.tree['columns'], (150, 190, 140, 400)):
            self.tree.column(col, width=width, minwidth=55)
        scroll = ttk.Scrollbar(self.frame, command=self.tree.yview)
        scroll.grid(row=10, column=4, sticky='ns')
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.bind('<<TreeviewSelect>>', self.detail)
        self.tree.bind('<Double-1>', self.open_original)
        self.status = ttk.Label(self.frame, wraplength=750)
        self.status.grid(row=11, column=0, columnspan=3, sticky='w')
        self.count = ttk.Label(self.frame)
        self.count.grid(row=11, column=3, sticky='e')
        self.text = tk.Text(self.frame, wrap='word', height=5, state='disabled')
        self.text.grid(row=12, column=0, columnspan=4, sticky='nsew')
        bar = self.bar(13)
        self.original = self.button('open', bar, self.open_original, 0, 0)
        self.button('copy', bar, self.copy, 0, 1)
        self.export_button = self.button('csv', bar, self.export, 0, 2)
        for var in (self.game, self.author, self.base, self.key):
            var.trace_add('write', self.reset)
        self.keyword.trace_add('write', self.refresh)
        self.translate()
        self.timer = root.after(80, self.poll)
        root.protocol("WM_DELETE_WINDOW", self.close)

    def close(self):
        self.stop.set()
        self.root.after_cancel(self.timer)
        self.root.destroy()

    def tr(self, key, *args):
        template = TEXT[key][LANGUAGES.index(self.lang.get())] if key in TEXT else key
        return template.format(*args)

    def label(self, key, row, col):
        widget = ttk.Label(self.frame)
        widget.grid(row=row, column=col, sticky='w', padx=3)
        self.labels.append((widget, key, ()))

    def entry(self, key, var, row, col, mask='', locked=True):
        self.label(key, row, col)
        widget = ttk.Entry(self.frame, textvariable=var, show=mask)
        widget.grid(row=row, column=col+1, sticky='ew', padx=4, pady=3)
        if locked:
            self.inputs.append(widget)
        return widget

    def combo(self, var, values, row, col, change=None):
        widget = ttk.Combobox(self.frame, textvariable=var, values=values, state='readonly')
        widget.grid(row=row, column=col, sticky='ew', padx=4, pady=3)
        if change:
            widget.bind('<<ComboboxSelected>>', change)
        return widget

    def check(self, key, var, row, col, command):
        widget = ttk.Checkbutton(self.frame, variable=var, command=command)
        widget.grid(row=row, column=col, columnspan=2, sticky='w', padx=3)
        self.labels.append((widget, key, ()))
        if key == 'demo':
            self.inputs.append(widget)

    def bar(self, row):
        bar = ttk.Frame(self.frame)
        bar.grid(row=row, column=0, columnspan=4, sticky='w', pady=5)
        return bar

    def button(self, key, frame, command, row, col, args=()):
        widget = ttk.Button(frame, command=command)
        widget.grid(row=row, column=col, padx=3)
        self.labels.append((widget, key, args))
        if key == 'days':
            self.inputs.append(widget)
        return widget

    def set_days(self, n):
        a, b = preset(n)
        self.start.set(a)
        self.end.set(b)

    def translate(self, *_):
        for widget, key, args in self.labels:
            widget.configure(text=self.tr(key, *args))
        for col in self.tree['columns']:
            self.tree.heading(col, text=self.tr(col))
        self.mod_options()
        self.status.configure(text=self.tr(self.status_key, *self.status_args))
        self.refresh()
        self.controls()

    def mod_options(self):
        idx = max(0, self.mod_box.current())
        names = [self.tr('all')] + [f"{m['name']} (#{m['id']})" for m in self.mods]
        self.mod_box.configure(values=names)
        self.mod_box.current(idx if idx < len(names) else 0)

    def mode(self):
        self.author.set(Demo.author if self.demo.get() else '')
        self.reset()

    def reset(self, *_):
        self.mods, self.rows = [], []
        self.mod_options()
        self.refresh()
        self.set_status('demo_hint' if self.demo.get() else 'ready')
        self.controls()

    def controls(self):
        for widget in self.inputs:
            widget.state(['disabled'] if self.busy else ['!disabled'])
        for widget in (self.base_entry, self.key_entry):
            widget.state(['disabled'] if self.busy or self.demo.get() else ['!disabled'])
        self.list_button.state(['disabled'] if self.busy else ['!disabled'])
        for widget in (self.search_button, self.mod_box):
            widget.state(['disabled'] if self.busy or not self.mods else ['!disabled'])
        self.cancel.state(['!disabled'] if self.busy else ['disabled'])
        self.access.state(['disabled'] if self.demo.get() else ['!disabled'])

    def set_status(self, key, *args):
        self.status_key, self.status_args = key, args
        self.status.configure(text=self.tr(key, *args))

    def client(self):
        return Demo() if self.demo.get() else API(self.base.get(), self.key.get(), self.stop)

    def load(self):
        if self.busy:
            return
        self.reset()
        slug, author = GAMES[self.game.get()], self.author.get().strip()
        try:
            if not author:
                raise Problem('author')
            api = self.client()
        except Problem as exc:
            self.set_status(exc.args[0])
            return
        self.launch(lambda: self.events.put(('catalog', catalog(api, slug, author))))

    def search(self):
        if self.busy or not self.mods:
            return
        try:
            bounds = period(self.start.get(), self.end.get())
            api = self.client()
        except Problem as exc:
            self.set_status(exc.args[0])
            return
        slug, gid = GAMES[self.game.get()], self.gid
        idx = self.mod_box.current()
        mods = self.mods if idx == 0 else [self.mods[idx - 1]]
        self.rows = []
        self.refresh()

        def work():
            failures = []
            for i, mod in enumerate(mods, 1):
                if self.stop.is_set():
                    raise Cancelled
                self.events.put(('progress', (i, len(mods), mod['name'])))
                try:
                    rows = list(get_rows(api, slug, gid, mod, bounds))
                except Problem as exc:
                    if exc.args[0] in (403, 404):
                        failures.append((mod['name'], exc.args[0]))
                        continue
                    raise
                self.events.put(('rows', rows))
            self.events.put(('finished', failures))
        self.launch(work)

    def launch(self, work):
        self.stop.clear()
        self.busy = True
        self.controls()
        self.set_status('loading')

        def worker():
            try:
                work()
            except Cancelled:
                self.events.put(('error', 'stopped'))
            except Problem as exc:
                self.events.put(('error', exc.args[0]))
            except Exception:
                self.events.put(('error', 'format'))
            finally:
                self.events.put(('idle', None))
        threading.Thread(target=worker, daemon=True).start()

    def poll(self):
        changed = False
        while True:
            try:
                kind, data = self.events.get_nowait()
            except queue.Empty:
                break
            if kind == 'catalog':
                self.gid, self.mods = data
                self.mod_options()
                if self.mods:
                    self.set_status('loaded', len(self.mods))
                else:
                    self.set_status('empty')
            elif kind == 'rows':
                self.rows.extend(data)
                changed = True
            elif kind == 'progress':
                i, total, title = data
                self.status.configure(text=f'{i}/{total}  {title}')
            elif kind == 'finished':
                self.set_status('partial' if data else 'done')
                if data:
                    messagebox.showwarning(self.tr('partial'), '\n'.join(f'{n} — HTTP {c}' for n, c in data))
            elif kind == 'error':
                if isinstance(data, int):
                    self.set_status('http', data)
                else:
                    self.set_status(data)
            elif kind == 'idle':
                self.busy = False
                self.controls()
        if changed:
            self.refresh()
        self.timer = self.root.after(80, self.poll)

    def refresh(self, *_):
        self.tree.delete(*self.tree.get_children())
        self.shown = sorted((r for r in self.rows if visible(r, self.keyword.get(),
                            self.hide.get(), self.include.get())), reverse=True, key=lambda r: r[0])
        for i, r in enumerate(self.shown):
            self.tree.insert('', 'end', iid=str(i), values=(r[0], r[1], r[2] + (' ★' if r[3] else ''),
                                                           ' '.join(r[4].split())[:220]))
        self.count.configure(text=self.tr('count', len(self.shown), len(self.rows)))
        self.export_button.state(['!disabled'] if self.shown else ['disabled'])
        self.detail()

    def selected(self):
        selected = self.tree.selection()
        return self.shown[int(selected[0])] if selected else None

    def detail(self, *_):
        row = self.selected()
        self.original.state(['!disabled'] if row and row[9] else ['disabled'])
        self.text.configure(state='normal')
        self.text.delete('1.0', 'end')
        if row:
            self.text.insert('end', f'{row[0]} | {row[1]} | {row[2]}\n\n{row[4]}')
            if row[5]:
                self.text.insert('end', f"\n\n{self.tr('parent')} {row[5]}\n{row[6] or self.tr('missing')}")
            self.text.insert('end', '\n\n' + row[9])
        self.text.configure(state='disabled')

    def open_original(self, *_):
        row = self.selected()
        if row and row[9]:
            webbrowser.open(row[9])

    def copy(self):
        row = self.selected()
        if row:
            self.root.clipboard_clear()
            self.root.clipboard_append(row[4])

    def export(self):
        path = filedialog.asksaveasfilename(defaultextension='.csv', filetypes=[('CSV', '*.csv')],
                                            initialfile='modio_comments.csv')
        if path:
            try:
                save_csv(path, [self.tr(k) for k in COLUMNS], self.shown)
                self.set_status('saved', len(self.shown))
            except OSError:
                self.set_status('write')


if __name__ == '__main__':
    root = tk.Tk()
    App(root)
    root.mainloop()
