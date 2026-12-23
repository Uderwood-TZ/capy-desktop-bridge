"""Capy desktop UI driver. The requested free model route is immutable."""
import json
import time

from cdp import CDP, CdpError

MODEL = "DeepSeek V4.1 Flash 1214"
EFFORT = "Max"
SPEED = "Ultrafast"
ROUTE = "deepseek/deepseek-v4.1-flash-1214-ads"
LOCKED = {"model": MODEL, "effort": EFFORT, "speed": SPEED, "billing": "free_with_ads"}


class RouteUnavailable(CdpError):
    def __init__(self, message, code="ROUTE_UNVERIFIED"):
        super().__init__(message)
        self.code = code


def clean(value):
    return (value or "").replace("\ufeff", "").replace("\u00a0", " ").replace("\r\n", "\n").strip()


def exact_model(summary):
    return clean(summary).splitlines() == [MODEL, EFFORT + " " + SPEED]


HELPERS = r"""
const vis=e=>!!e&&(e.offsetWidth||e.offsetHeight||e.getClientRects().length);
const norm=v=>(v||'').replace(/\ufeff/g,'').replace(/\xa0/g,' ').replace(/\r\n/g,'\n').trim();
const lines=e=>norm(e?.innerText).split('\n').map(x=>x.trim()).filter(Boolean);
const command=()=>[...document.querySelectorAll('[role=dialog][aria-label="Command menu"]')].filter(vis).at(-1);
const editor=()=>command()?.querySelector('[role=textbox][aria-label=Message][contenteditable=true]');
const model=()=>command()?.querySelector('button[aria-label=Model]');
const machine=()=>command()?.querySelector('button[aria-label=Machine]');
const dialogs=()=>[...document.querySelectorAll('[role=dialog]')].filter(vis);
const rejection=()=>dialogs().find(d=>d!==command()&&/free version isn't available|isn't available in your region|not available in your region/i.test(d.innerText));
const freeRow=()=>[...document.querySelectorAll('[role=option][data-nav]')].find(e=>vis(e)&&e.getAttribute('data-nav').endsWith(':deepseek/deepseek-v4.1-flash-1214-ads')&&lines(e)[0]==='DeepSeek V4.1 Flash 1214'&&lines(e).includes('Free with ads'));
const pickerOpen=()=>!![...document.querySelectorAll('[role=listbox][aria-label=Models]')].find(vis);
const activeModel=()=>[...document.querySelectorAll('button[aria-label=Model]')].find(e=>vis(e)&&!command()?.contains(e));
const identity=()=>/^\/thread\/jam_[A-Za-z0-9]+$/.test(location.pathname)?location.pathname:null;
const stopControl=()=>[...document.querySelectorAll('button[aria-label],button[title]')].find(e=>vis(e)&&/^(Stop|Stop agent|Stop response|Stop generation|Interrupt|Cancel turn)$/i.test(e.getAttribute('aria-label')||e.title||''));
"""


class Browser:
    def __init__(self, port, owner, verifier):
        self.port = port
        self.owner = owner
        self.verifier = verifier
        self.cdp = CDP(port)

    def verify(self):
        self.verifier(self.owner, self.port)

    def action(self, body):
        self.verify()
        return self.cdp.evaluate("(() => {" + HELPERS + body + "})()")

    def until(self, body, seconds=12, description="Capy controls"):
        limit = time.monotonic() + seconds
        while time.monotonic() < limit:
            result = self.action(body)
            if result:
                return result
            time.sleep(0.25)
        raise CdpError("Capy did not confirm " + description + ".")

    def key(self, key, code, virtual_key):
        self.verify()
        for kind in ("keyDown", "keyUp"):
            self.cdp.request("Input.dispatchKeyEvent", {"type": kind, "key": key,
                             "code": code, "windowsVirtualKeyCode": virtual_key})

    def escape(self):
        self.key("Escape", "Escape", 27)

    def close_rejection(self):
        message = self.action("const d=rejection();return d?norm(d.innerText):null;")
        if message:
            self.action("const d=rejection();const b=[...d?.querySelectorAll('button')||[]].find(x=>norm(x.innerText)==='Close');if(b)b.click();return !!b;")
        return message

    def close_empty_command(self):
        if self.action("return !!command()&&!norm(editor()?.innerText);"):
            self.escape()

    def new_command(self):
        self.close_rejection()
        if self.action("return pickerOpen();"):
            self.escape()
        if self.action("return !!command();"):
            if self.action("return !!norm(editor()?.innerText);"):
                raise RouteUnavailable("An existing Capy draft was preserved.", "DRAFT_PRESENT")
        else:
            self.action("const b=[...document.querySelectorAll('button[aria-label=\"New thread\"]')].find(vis);if(!b)throw Error('New thread unavailable');b.click();return true;")
        self.until("return !!editor()&&!!model()&&!norm(editor()?.innerText);", description="an empty new-thread composer")

    def selected_free_route(self):
        self.action("model().click();return true;")
        self.until("return !!freeRow();", description="the exact free model row")
        selected = self.action("const e=freeRow();return !!e&&(e.getAttribute('aria-selected')==='true'||e.getAttribute('aria-checked')==='true'||e.getAttribute('data-selected')==='true');")
        self.escape()
        return selected

    def choose_locked_route(self):
        self.new_command()
        self.action("model().click();return true;")
        self.until("return !!freeRow();", description="the exact Free with ads DeepSeek 1214 model row")
        self.action("const row=freeRow();if(!row||row.getAttribute('aria-disabled')==='true'||row.hasAttribute('data-disabled'))throw Error('Free model unavailable');row.click();return true;")
        for _ in range(24):
            denial = self.close_rejection()
            if denial:
                self.close_empty_command()
                raise RouteUnavailable(denial, "FREE_REGION_UNAVAILABLE")
            if not self.action("return pickerOpen();"):
                break
            time.sleep(0.25)
        # Identical paid and free model names are possible. Require the exact
        # free row's checked state before treating the selection as usable.
        if not self.selected_free_route():
            self.close_empty_command()
            raise RouteUnavailable("Capy did not confirm that the exact ad-supported free model is selected.")
        summary = self.action("return norm(model()?.innerText);")
        if not exact_model(summary):
            self.close_empty_command()
            raise RouteUnavailable("Capy did not confirm DeepSeek 1214 Max Ultrafast: " + (summary or "empty model label"))
        return dict(LOCKED)

    def choose_local_machine(self):
        self.action("const b=machine();if(!b)throw Error('Machine missing');b.click();return true;")
        local = self.until("const e=[...document.querySelectorAll('[role=menuitem]')].find(x=>vis(x)&&lines(x).includes('This PC'));return e?lines(e)[0]:null;", description="the local This PC machine")
        name = json.dumps(local, ensure_ascii=False)
        self.action(f"const e=[...document.querySelectorAll('[role=menuitem]')].find(x=>vis(x)&&lines(x).includes('This PC')&&lines(x)[0]==={name});if(!e)throw Error('Local machine changed');e.click();return true;")
        self.until(f"return lines(machine()).includes({name});", description="the local machine selection")

    def status(self):
        try:
            selected = self.choose_locked_route()
            self.close_empty_command()
            return {"ready": True, "status": "ready", "selected": selected, "submitted": False}
        except CdpError as exc:
            return {"ready": False, "status": "unavailable", "code": getattr(exc, "code", "APP_UNAVAILABLE"),
                    "error": str(exc), "submitted": False}

    def submit(self, prompt, before_send):
        selected = self.choose_locked_route()
        self.choose_local_machine()
        if not self.selected_free_route() or not exact_model(self.action("return norm(model()?.innerText);")):
            raise RouteUnavailable("The locked free model changed after selecting the local machine.")
        prior = self.action("return identity();")
        self.action("editor().focus();return document.activeElement===editor();")
        self.verify()
        self.cdp.request("Input.insertText", {"text": prompt})
        expected = json.dumps(clean(prompt), ensure_ascii=False)
        summary = json.dumps(MODEL + "\n" + EFFORT + " " + SPEED)
        self.until(f"return norm(editor()?.innerText)==={expected}&&norm(model()?.innerText)==={summary}&&!rejection();", description="the exact prompt and fixed model")
        before_send(prior, selected)
        self.key("Enter", "Enter", 13)

    def read(self):
        return self.action(r"""const users=[...document.querySelectorAll('[data-slot=user-message]')];
            const user=users.at(-1);const bubble=user?.querySelector('[data-slot=user-bubble]');
            const rows=[...document.querySelectorAll('[data-chat-row-id]')];const index=rows.indexOf(user?.closest('[data-chat-row-id]'));
            const agents=index>=0?rows.slice(index+1).flatMap(r=>[...r.querySelectorAll('[data-slot=agent-message]')]):[];
            const sections=agents.flatMap(a=>[...a.querySelectorAll('[data-slot=message-section]')]);
            const answer=sections.map(s=>norm(s.firstElementChild?.innerText)).filter(Boolean).join('\n\n');
            const modelSummary=norm(activeModel()?.innerText);const busy=!!stopControl();
            const denial=rejection();
            return {identity:identity(),prompt:norm(bubble?.firstElementChild?.innerText),answer,model_summary:modelSummary,busy,
                complete:!!sections.length&&!!answer&&!busy&&!!sections.at(-1)?.querySelector('[data-slot=message-footer]'),
                error:denial?norm(denial.innerText):null};""")

    def recover_prepared(self, prompt):
        draft = self.action("return norm(editor()?.innerText);")
        if not draft:
            return True
        if draft != clean(prompt):
            return False
        self.action("const e=editor();e.focus();const r=document.createRange();r.selectNodeContents(e);const s=getSelection();s.removeAllRanges();s.addRange(r);return true;")
        self.key("Backspace", "Backspace", 8)
        self.until("return !norm(editor()?.innerText);", description="clearing the exact unsent draft")
        return True

    def stop(self):
        return self.action("const b=stopControl();if(!b)return false;b.click();return true;")

    def close(self):
        self.cdp.__exit__()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()
