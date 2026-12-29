"""Optional DOM regression tests. No accounts, real profiles or network requests."""
from pathlib import Path
import shutil
import unittest

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None


SOURCE = Path(__file__).resolve().parent
GOLD = 'rgb(197, 161, 103)'
FOREST = 'rgb(16, 25, 24)'
SELECT = 'rgb(45, 72, 66)'
IVORY = 'rgb(244, 235, 214)'


@unittest.skipUnless(sync_playwright and shutil.which("chromium"), "Needs Playwright and Chromium")
class Selectors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pw = sync_playwright().start()
        cls.addClassCleanup(pw.stop)
        cls.browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        cls.addClassCleanup(cls.browser.close)

    def scene(self, sheet, html, defaults=""):
        self.page = self.browser.new_page(offline=True)
        self.addCleanup(self.page.close)
        self.page.set_content(html)
        if defaults:
            self.page.add_style_tag(content=defaults)
        css = (SOURCE / sheet).read_text()
        # Chromium does not recognize Gecko's browser-document guard.
        if sheet == "zen/aurelorn.css":
            css = css.replace('@-moz-document url("chrome://browser/content/browser.xhtml")', '@media all')
        self.page.add_style_tag(content=css)

    def check(self, selector, key, value):
        computed = self.page.locator(selector).evaluate(
            "(el,key)=>getComputedStyle(el).getPropertyValue(key).trim()", key)
        self.assertEqual(computed, value, (selector, key))

    def check_selection(self, selector):
        self.check(selector, "background-color", SELECT)
        self.check(selector, "box-shadow", "none")

    def test_zen_new_tab_on_light_desktop(self):
        self.scene("zen/aurelorn.css", """
          <div id="main-window">
            <button id="tabs-newtab-button" in-urlbar="true">New Tab</button>
            <div id="urlbar"><div class="urlbar-background"></div></div>
          </div>""", "#urlbar { color-scheme: light; }")
        self.check_selection("#tabs-newtab-button")
        self.check("#tabs-newtab-button", "color", IVORY)
        self.check("#urlbar", "color-scheme", "dark")
        self.check(".urlbar-background", "background-color", "rgb(11, 18, 17)")
        self.page.locator("#main-window").evaluate("el=>el.setAttribute('privatebrowsingmode','temporary')")
        self.check("#urlbar", "color-scheme", "light")

    def test_music(self):
        self.scene("spotify/user.css", """
          <div class="encore-dark-theme">
            <div data-testid="now-playing-bar">
              <button data-testid="control-button-playpause">
                <span class="encore-button-primary__inner">Play</span>
              </button>
              <div class="progress-bar"></div>
            </div>
            <div id="Desktop_PanelContainer_Id"><div aria-colcount="3">
              <div id="traits-list-row-3">
                <div data-encore-id="listRowTitle"
                     class="encore-internal-color-text-bright-accent">Song</div>
              </div>
            </div></div>
          </div>""", ".encore-dark-theme { --boxsmarchy-accent: ivory; }")
        self.check(".encore-button-primary__inner", "background-color", GOLD)
        self.check(".encore-button-primary__inner", "color", FOREST)
        self.check(".progress-bar", "--fg-color", "#C5A167")
        self.check_selection("#traits-list-row-3")
        self.check("[data-encore-id]", "color", IVORY)
        self.check(".encore-dark-theme", "--boxsmarchy-accent", "#C5A167")

    def test_chat(self):
        self.scene("discord/quickCss.css", """
          <div id="app-mount">
            <div class="sidebarList_abc">
              <div class="modeSelected_abc"><a class="link_abcd" aria-current="page">chat</a></div>
            </div>
            <div class="privateChannels_abc"><div class="selected_abc">DM</div></div>
            <div role="tab" class="addFriend_111">Add Friend</div>
            <section class="message_abc mentioned_def">
              <span class="messageContent_ab"><span class="mention">name</span></span>
            </section>
            <div class="membersWrap_111"><div class="members_333">Members</div></div>
            <div class="channelTextArea_abc">
              <div class="scrollableContainer_abc"><input></div>
            </div>
          </div>""", """
            [class*="mentioned_"]::before { content: ""; background-color: gold !important; width: 2px; }
          """)
        self.page.locator("input").focus()
        for selector in (".link_abcd", ".selected_abc"):
            self.check_selection(selector)
        self.check(".mentioned_def", "background-color", SELECT)
        self.check(".mentioned_def", "box-shadow", f"{GOLD} 2px 0px 0px 0px inset")
        self.assertEqual(self.page.locator(".mentioned_def").evaluate(
            "el => getComputedStyle(el, '::before').content"), "none")
        self.check("[role=tab]", "color", FOREST)
        self.check("[role=tab]", "background-color", GOLD)
        self.check(".mention", "background-color", SELECT)
        self.check(".members_333", "background-color", "rgb(25, 39, 37)")
        self.check(".scrollableContainer_abc", "outline-color", GOLD)

    def test_chat_reply_highlight(self):
        self.scene("discord/quickCss.css", """
          <div id="app-mount">
            <section id="incoming" class="message_abc mentioned_abc">
              <div class="repliedMessage_abc">Previous message</div>
              <span class="username_abc" style="color:yellow">Author</span>
              <time>10:00</time><div class="messageContent_abc">Reply</div>
            </section>
            <section id="outgoing" class="message_abc hasReply_abc">
              <div class="repliedMessage_abc">Quoted <span class="mention">@me</span></div>
              My reply
            </section>
            <section id="self" class="message_abc mentioned_abc hasReply_abc" data-is-self="true">
              Own reply with a mention
            </section>
            <section id="other" class="message_abc" data-is-self="false">
              <div id="message-reply-context-1">Another conversation</div>Reply to someone else
            </section>
            <section class="message_abc replying_abc">Composing a reply</section>
            <div data-flash="true"><section class="message_abc">Jump target</section></div>
            <section class="message_abc ordinary">Ordinary message</section>
          </div>""", """
            .mentioned_abc::before, .replying_abc::before { content: ""; background: gold; }
            .messageContent_abc, time { color: white; }
          """)
        for selector in ("#incoming", "#outgoing", "#self", "#other"):
            background = SELECT if selector == "#incoming" else "rgba(0, 0, 0, 0)"
            edge = f"{GOLD} 2px 0px 0px 0px inset" if selector == "#incoming" else "none"
            self.check(selector, "background-color", background)
            self.check(selector, "box-shadow", edge)
            self.page.locator(selector).hover()
            self.check(selector, "background-color", GOLD)
            self.check(selector, "box-shadow", f"{SELECT} 2px 0px 0px 0px inset")
            if selector == "#incoming":
                self.check(".messageContent_abc", "color", FOREST)
                self.check("time", "color", FOREST)
                self.check(".username_abc", "color", "rgb(255, 255, 0)")
            self.page.locator(".ordinary").hover()
            self.check(selector, "background-color", background)
            self.check(selector, "box-shadow", edge)
        for selector in (".replying_abc", "[data-flash] section"):
            self.check(selector, "background-color", GOLD)
            self.check(selector, "box-shadow", f"{SELECT} 2px 0px 0px 0px inset")
        self.check(".ordinary", "box-shadow", "none")

    def test_chat_titlebar(self):
        self.scene("discord/quickCss.css", """
          <div id="app-mount">
            <header><nav>Back / Forward</nav><span>Friends</span><div><button>×</button></div></header>
            <main>Channels</main>
          </div>""", """
            body { margin: 0; container-name: body; --gap: 12px;
                   --top-bar-height: var(--gap); --top-bar-button-position: titlebar;
                   --window-controls-padding: 6px;
                   --custom-app-top-bar-height: var(--top-bar-height); }
            header { display: flex; justify-content: space-between; align-items: center;
                     height: var(--custom-app-top-bar-height); }
            header > div { padding-right: var(--window-controls-padding); }
            header button { width: 32px; height: var(--custom-app-top-bar-height); }
            @container body style(--top-bar-button-position: titlebar) {
              header nav, header span { display: none; }
              header > div { position: absolute; top: calc(var(--top-bar-height) + 9px); }
            }
          """)
        self.check("body", "--gap", "12px")
        self.check("header", "height", "32px")
        for selector in ("header nav", "header span", "header button"):
            box = self.page.locator(selector).bounding_box()
            self.assertIsNotNone(box, selector)
            self.assertEqual(box["y"] + box["height"] / 2, 16, selector)
        self.check("header button", "height", "32px")
        self.check("header > div", "padding-right", "0px")
        self.assertEqual(self.page.locator("main").bounding_box()["y"], 32)

    def test_notes(self):
        self.scene("obsidian/aurelorn.css", """
          <body class="theme-dark">
            <div class="markdown-preview-view markdown-rendered"><h1>Book</h1><blockquote>Quote</blockquote></div>
            <div class="markdown-source-view"><span class="cm-header-1">Title</span></div>
            <div class="nav-file-title is-active">Active</div>
            <span class="search-result-file-matched-text">word</span>
          </body>""", """
            .theme-dark { --text-title-h1: red }
            .markdown-rendered h1, .cm-header-1 { color: var(--text-title-h1) }
            .markdown-rendered blockquote { border-left: 3px solid #C5A167 }
          """)
        self.check("h1", "color", GOLD)
        self.check(".cm-header-1", "color", GOLD)
        self.check(".nav-file-title", "color", IVORY)
        self.check_selection(".nav-file-title")
        self.check("blockquote", "background-color", SELECT)
        self.check("blockquote", "border-left-width", "0px")
        self.check(".search-result-file-matched-text", "color", FOREST)
        self.check(".search-result-file-matched-text", "background-color", GOLD)
        self.page.evaluate("document.body.className = 'theme-light'")
        self.check("body", "--aurelorn-gold", "")
