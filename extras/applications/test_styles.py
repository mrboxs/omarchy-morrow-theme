"""Optional DOM regression tests. No accounts, real profiles or network requests."""
from pathlib import Path
import shutil
import unittest

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None


SOURCE = Path(__file__).resolve().parent
GOLD = 'rgb(255, 226, 167)'
INK = 'rgb(31, 26, 47)'
SELECT = 'rgb(72, 53, 98)'
LAVENDER = 'rgb(191, 155, 255)'
MENTION = 'rgb(65, 48, 71)'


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
        if sheet == "zen/morrow.css":
            css = css.replace('@-moz-document url("chrome://browser/content/browser.xhtml")', '@media all')
        self.page.add_style_tag(content=css)

    def check(self, selector, key, value):
        computed = self.page.locator(selector).evaluate(
            "(el,key)=>getComputedStyle(el).getPropertyValue(key).trim()", key)
        self.assertEqual(computed, value, (selector, key))

    def check_selection(self, selector):
        self.check(selector, "background-color", SELECT)
        self.check(selector, "box-shadow", f"{LAVENDER} 3px 0px 0px 0px inset, rgb(128, 97, 169) 0px 0px 0px 1px inset")

    def test_zen_new_tab_on_light_desktop(self):
        self.scene("zen/morrow.css", """
          <div id="main-window">
            <div class="tabbrowser-tab" visuallyselected><div class="tab-stack">
              <div class="tab-background"></div><div class="tab-content"><span class="tab-label">Tab</span></div>
            </div></div>
            <div class="urlbarView-row" selected><span class="urlbarView-title">Suggestion</span></div>
            <button id="tabs-newtab-button" in-urlbar="true">New Tab</button>
            <div id="urlbar"><div class="urlbar-background"></div></div>
          </div>""", "#urlbar { color-scheme: light; }")
        for selector in ("#tabs-newtab-button", ".tab-background", ".urlbarView-row"):
            self.check_selection(selector)
        for selector in (".urlbarView-title", ".tab-label"):
            self.check(selector, "color", GOLD)
        self.check("#tabs-newtab-button", "color", GOLD)
        self.check("#urlbar", "color-scheme", "dark")
        self.check(".urlbar-background", "background-color", "rgb(26, 21, 40)")
        self.page.locator("#main-window").evaluate("el=>el.setAttribute('privatebrowsingmode','temporary')")
        self.check("#urlbar", "color-scheme", "light")
        self.page.locator("#main-window").evaluate("""el=>{
          el.removeAttribute('privatebrowsingmode'); el.setAttribute('zen-little-window','true')
        }""")
        self.check(".tab-background", "box-shadow", "none")

    def test_music(self):
        self.scene("spotify/user.css", """
          <div class="encore-dark-theme">
            <div id="Desktop_LeftSidebar_Id" style="width:197px"></div>
            <div class="main-view-container">
              <div class="main-entityHeader-backgroundColor"></div>
              <div class="main-trackList-trackListRow main-trackList-active" id="playing">
                <span class="main-trackList-rowTitle">Playing</span>
              </div>
              <div class="main-trackList-trackListRow" id="paused"></div>
            </div>
            <div data-testid="now-playing-bar">
              <button data-testid="control-button-queue" aria-pressed="true">Queue</button>
              <button data-testid="control-button-playpause">
                <span class="encore-button-primary__inner">Play</span>
              </button>
              <div class="progress-bar"></div>
            </div>
            <div id="Desktop_PanelContainer_Id" style="width:291px">
            <div class="main-trackList-queuePanelTracklist">
              <div id="queued" class="main-trackList-trackListRow main-trackList-active"></div>
            </div>
            <div aria-colcount="3">
              <div id="traits-list-row-3">
                <div data-encore-id="listRowTitle"
                     class="encore-internal-color-text-bright-accent">Song</div>
              </div>
            </div></div>
          </div>""", ".encore-dark-theme { --boxsmarchy-accent: ivory; }")
        self.check(".encore-button-primary__inner", "background-color", GOLD)
        self.check(".encore-button-primary__inner", "color", INK)
        self.check(".progress-bar", "--fg-color", "#FFE2A7")
        for selector in ("#traits-list-row-3", "#playing", "#queued"):
            self.check_selection(selector)
        self.check("#paused", "box-shadow", "none")
        self.check(".main-trackList-rowTitle", "color", GOLD)
        self.check("[data-testid=control-button-queue]", "color", GOLD)
        self.check("[data-testid=now-playing-bar]", "background-color", "rgb(43, 34, 63)")
        self.check("#Desktop_LeftSidebar_Id", "width", "197px")
        self.check("#Desktop_PanelContainer_Id", "width", "291px")
        self.assertIn("data:image/svg+xml", self.page.locator(".main-entityHeader-backgroundColor")
                      .evaluate("el=>getComputedStyle(el).backgroundImage"))
        self.page.locator("button[data-testid=control-button-playpause]").evaluate("el=>el.disabled=true")
        self.check(".encore-button-primary__inner", "background-color", "rgba(0, 0, 0, 0)")
        self.check("[data-encore-id]", "color", GOLD)
        self.check(".encore-dark-theme", "--boxsmarchy-accent", "#FFE2A7")
        self.page.emulate_media(contrast="more")
        self.check(".encore-dark-theme", "--boxsmarchy-accent", "ivory")

    def test_playlist_header_layers(self):
        # The 1.3 client renders either one dynamic layer or two static layers.
        self.scene("spotify/user.css", """
          <div class="encore-dark-theme"><div class="main-view-container">
            <div data-testid="entity-header" class="main-entityHeader-containerNormal">
              <div id="dynamic" data-seamless-gradient="true" style="--background-base:black"></div>
              <div class="main-entityHeader-contentWrapper">Story</div>
            </div>
            <div data-testid="entity-header" class="main-entityHeader-containerNormal">
              <div id="solid" style="background-color:black"></div><div id="shade"></div>
              <div class="main-entityHeader-contentWrapper">Chapters</div>
            </div>
            <div data-testid="entity-header" class="main-entityHeader-container">
              <div id="art"></div><div class="main-entityHeader-contentWrapper">Cover</div>
            </div>
          </div></div>""")
        for selector in ("#dynamic", "#solid"):
            self.assertIn("data:image/svg+xml", self.page.locator(selector)
                          .evaluate("el=>getComputedStyle(el).backgroundImage"))
        for selector in ("#art", "#shade"):
            self.check(selector, "background-image", "none")
        self.page.emulate_media(forced_colors="active")
        self.check("#dynamic", "background-image", "none")

    def test_chat(self):
        self.scene("discord/quickCss.css", """
          <div id="app-mount">
            <div class="sidebarList_abc" style="width:165px">
              <div class="header_abc" style="display:flex">
                <div class="name_xyz">The Knight and the Fairy in the Realm of Borrowed Light</div>
                <button style="flex:none">Menu</button>
              </div>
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
        self.check(".name_xyz", "text-overflow", "ellipsis")
        self.assertTrue(self.page.locator(".name_xyz").evaluate("el=>el.scrollWidth>el.clientWidth"))
        self.assertTrue(self.page.locator(".header_abc").evaluate("el=>el.scrollWidth===el.clientWidth"))
        self.assertIn("data:image/svg+xml", self.page.locator(".name_xyz")
                      .evaluate("el=>getComputedStyle(el, '::after').backgroundImage"))
        for selector in (".link_abcd", ".selected_abc"):
            self.check_selection(selector)
        self.check(".mentioned_def", "background-color", MENTION)
        self.check(".mentioned_def", "box-shadow", f"{GOLD} 2px 0px 0px 0px inset")
        self.assertEqual(self.page.locator(".mentioned_def").evaluate(
            "el => getComputedStyle(el, '::before').content"), "none")
        self.check("[role=tab]", "color", INK)
        self.check("[role=tab]", "background-color", GOLD)
        self.check(".mention", "background-color", "rgb(99, 80, 107)")
        self.check(".members_333", "background-color", "rgb(39, 31, 56)")
        self.check(".scrollableContainer_abc", "outline-color", LAVENDER)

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
            background = MENTION if selector == "#incoming" else "rgba(0, 0, 0, 0)"
            edge = f"{GOLD} 2px 0px 0px 0px inset" if selector == "#incoming" else "none"
            self.check(selector, "background-color", background)
            self.check(selector, "box-shadow", edge)
            self.page.locator(selector).hover()
            self.check(selector, "background-color", GOLD)
            self.check(selector, "box-shadow", f"{LAVENDER} 2px 0px 0px 0px inset")
            if selector == "#incoming":
                self.check(".messageContent_abc", "color", INK)
                self.check("time", "color", INK)
                self.check(".username_abc", "color", "rgb(255, 255, 0)")
            self.page.locator(".ordinary").hover()
            self.check(selector, "background-color", background)
            self.check(selector, "box-shadow", edge)
        for selector in (".replying_abc", "[data-flash] section"):
            self.check(selector, "background-color", GOLD)
            self.check(selector, "box-shadow", f"{LAVENDER} 2px 0px 0px 0px inset")
        self.check(".ordinary", "box-shadow", "none")
        self.page.emulate_media(forced_colors="active")
        self.check("#incoming", "box-shadow", "none")
        self.check("#app-mount", "--morrow-ribbon", "")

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
        self.scene("obsidian/morrow.css", """
          <body class="theme-dark">
            <div class="markdown-preview-view markdown-rendered"><h1>Book</h1><blockquote>Quote</blockquote></div>
            <div class="markdown-source-view"><span class="cm-header-1">Title</span></div>
            <div class="nav-file-title is-active">Active</div>
            <div class="markdown-preview-view"><hr></div><div class="is-live-preview"><hr></div>
            <span class="search-result-file-matched-text">word</span>
          </body>""", """
            .theme-dark { --text-title-h1: red }
            .markdown-rendered h1, .cm-header-1 { color: var(--text-title-h1) }
            .markdown-rendered blockquote { border-left: 3px solid #FFE2A7 }
          """)
        self.check("h1", "color", GOLD)
        self.check(".cm-header-1", "color", GOLD)
        self.check(".nav-file-title", "color", GOLD)
        self.check_selection(".nav-file-title")
        self.check("blockquote", "background-color", "rgb(55, 41, 79)")
        self.check("blockquote", "border-left-width", "2px")
        self.check(".search-result-file-matched-text", "color", INK)
        self.check(".search-result-file-matched-text", "background-color", GOLD)
        for rule in self.page.locator("hr").all():
            self.assertIn("data:image/svg+xml", rule.evaluate("el=>getComputedStyle(el,'::after').backgroundImage"))
        self.page.emulate_media(contrast="more")
        self.check("body", "--morrow-accent", "")
        self.page.emulate_media(contrast="no-preference")
        self.page.evaluate("document.body.className = 'theme-light'")
        self.check("body", "--morrow-accent", "")
