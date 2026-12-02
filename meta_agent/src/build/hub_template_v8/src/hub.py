"""The hub's one script (hub template v8, the script of v7, whose src/bridge.py and src/hub_rules.py quote the person's
words in English; v7 is v6 whose release by the hub may name the envelope of a hand-over's carry as
the card that answers an entry waiting on that carry (hub-11; meta_agent/tasks/035, 'hub-11, answered'); v6 is v5 whose releases are hub_release cards in releases/, whose stop is the
question's next revision with stopped, and whose ceiling the person writes later is the policy's next revision,
v<N>_hub_policy.json (meta_agent/tasks/035, 'The meta role's four asks, answered'); v5 is v4 with what the hub decides by itself under the person's policy, hub_policy.json
(meta_agent/tasks/035; the person, 2026-12-01); v4 is v3 with hub-8 and hub-9 of meta_agent/failures.jsonl, v3 is v2 with
hub-5, hub-6 and hub-7, and v2 is v1 with hub-1, hub-2 and hub-3): it writes the hub's cards from the session's words,
carries them through the bridge, opens a member's session and reads what came back. It reads no value to judge it and
computes none; what it decides by itself is what its policy lets it, each condition computed by src/hub_rules.py.

    python src/hub.py members
    python src/hub.py question --draft <draft.json>
    python src/hub.py agree --question <question id> --words "<the person's words, verbatim>"
    python src/hub.py tell --question <question id>
    python src/hub.py go --question <question id>
    python src/hub.py stop --question <question id> --words "<the person's words stopping it, verbatim>"
    python src/hub.py words --question <question id> --words "<the person's later words, verbatim>"
    python src/hub.py round --assignment <list item id> --asks "<what this round asks, in words>"
                            [--quote <question revision> <index> "<a part of the words>"]...
    python src/hub.py carry --assignment <assignment id> --session <this session's id> [--again]
    python src/hub.py brief --assignment <assignment id>
    python src/hub.py open --assignment <assignment id> --model <model> --effort <effort> --permission-mode <mode>
                           [--words "<the person's words naming them, verbatim>"]
    python src/hub.py wait [--slice <seconds>]
    python src/hub.py collect --session <this session's id>
    python src/hub.py handover --card <member folder>/outbox/<hand-over card> --to <member> --session <this session's id>
                               [--words "<the person's words for this crossing, verbatim>"]
    python src/hub.py release --result <a result's copy in inbox/> --held <its index in the result's held>
                              --quote <question revision> <index> "<the person's words releasing it>" [--item <item id>]...
    python src/hub.py release --result <a result's copy in inbox/> --held <its index in the result's held>
                              --answered-by <the card that answers it> --quote "<its words that answer it>" [--item <item id>]...
    python src/hub.py ceiling --mode <mode> --words "<the person's words naming it, verbatim>"
    python src/hub.py policy
    python src/hub.py status

members   what members.json lists, and for each member whether its folder is there, holds the build members.json names
          and can answer an assignment, what it gives to and takes from the others (its envelope/handovers.json), and
          each of its parameter rows (envelope/parameters.json): whether it holds a value, who chose it and on what basis,
          and whether it takes a hand-over (v2, hub-2), so that a split knows which settings stand already.
question  writes the person's question as a hub_question card in question/ and one assignment card per entry of the
          draft in assignments/, after checking that each goes to a member, answers items of the question, and that
          every item is answered by some assignment. The draft is JSON: {"question": the person's words verbatim,
          "done_when": [{"id", "what"}], "assignments": [{"to": member, "asks", "answers_items": [ids],
          "returns": [{"card": "result" | "handover", "to": hub or member}], "done_when", "round" (1 when absent)}]}.
          The question has no agreement yet: nothing is carried until `agree`. It prints the list to show the person.
agree     writes the question's next revision, v<N>_<file>, with the person's words agreeing to its list, verbatim.
tell      (v5) where the policy's list is tell_and_go: prints the list as the hub tells it to the person, and records
          under sessions/told/ when it was told; nothing is carried yet.
go        (v5) where the policy's list is tell_and_go and the list was told: writes the question's next revision with the
          hub's going ahead (agreed: by hub, the policy, told_at). Under ask_once it is refused, and the person agrees.
stop      (v6) writes the question's next revision with stopped: the person's words stopping it, verbatim, and the
          time; later revisions keep it, and nothing of the question is carried, opened or written as a round after it.
words     writes the question's next revision with the person's words given after the agreement appended to its
          person_words, verbatim, numbers included; the question, its items, its list and the agreement stay as they are
          (v2, hub-3; the person, 2026-11-21, 'Append to the question (Recommended)', 'Next round quotes them
          (Recommended)').
round     writes the next round of an assignment of the agreed list: a card to the same member, answering the same items,
          returning the same, naming the list item it carries on (list_item) and quoting, character for character, parts
          of the person's later words in the question's revisions (quotes); the person need not agree again, since the
          list is unchanged. What the round asks is the session's words given with --asks, with no digit in them (a
          number reaches a member only in a quote of the person), so that a round does not repeat what an earlier round
          asked beside quotes that say otherwise (v3, hub-6). It is written where no round of the list item has been
          carried yet, so that the first carry of an item may already quote the person's later words (v3, hub-7), or
          after the member answered the last round carried. A round not yet carried is superseded by a later one, and
          only the latest round of an item is carried. The card is then carried like any assignment (v2, hub-3).
carry     carries one assignment into its member's inbox/<thread>/ through the bridge on the hub's trigger, only where
          the person agreed to the list that holds it, only once every hand-over the member takes from another
          member of this hub (its envelope/handovers.json takes) has crossed into its inbox (v2, hub-1), and only where
          it is the latest round of its list item (v3, hub-7); --again carries the same assignment once more, as the next round
          of its thread, after the member answered the last one. It prints the pointer a message to the member carries.
brief     prints the brief of a member's session: the path of the assignment in its inbox and its hash, and nothing else.
open      starts the member's session, fresh, in the member's folder, with the brief on its standard input, on the
          model, effort and permission mode given. Where hub_policy.json writes no ceiling_mode, they are the person's,
          and their words naming them are given and kept with the record; where the person wrote a ceiling (v5), the
          hub chooses them, the mode at or below the ceiling in the order plan, default, acceptEdits, auto, and a mode
          above it is refused. It returns at once; the session runs on by itself.
wait      waits until every session `open` started has ended, or until the slice has passed, and says which are running.
collect   carries each result a member wrote to this hub, answering an assignment of this hub, into inbox/<thread>/,
          on the hub's trigger; a result already carried is not carried again.
handover  carries a hand-over card from one member to another. With no --words (v5): on the hub's trigger under its
          policy, where every condition of the person's rule holds for the card (declared, registry_unit, not_held,
          not_e6), the bridge computing them with src/hub_rules.py and naming the policy in the envelope; where one
          fails, it is not carried: it is held and put to the person, quoting the card and the conditions that failed,
          in a record under sessions/asks/, and it crosses on their word. With --words: on the person's word for that
          crossing, the bridge's trigger human, released by the person, run by this session with their words, verbatim.
release   records the person's release of one held entry of a result carried here, for the items of its assignment the
          person names (--item; all of them when none is named), quoting, character for character, the person's words
          that release it, which `words` has appended to the question first. Only the person releases what is held: a
          release is written on their words alone, never on a session's reading of a held entry. It is written under
          sessions/releases/, one file each, and names the result, the held entry, the items and the quote; it changes
          no card (v4, hub-8). With --answered-by (v5), where the policy's release is answered_by_card: the hub
          releases a held entry that another card answers, naming that card and quoting, character for character, its
          words that answer it: a revision of a question of this hub (a value the person already gave), or a card the
          bridge carried into this hub's or a member's inbox/ from a member other than the one that holds the entry
          (another member's input), the bytes its envelope states; or (v7, hub-11) the envelope of a hand-over's carry, in
          a member's inbox/<thread>/, beside the hand-over with the bytes it states, carried on the person's word or under
          one of this hub's policy revisions, which answers an entry that waits on that carry. An entry that waits on a
          safety value, a tolerance, a
          threshold or a permission stays the person's, and so does any where the policy says person_only.
          (v6) Either release is a hub_release card in releases/, rel-<hub>-<NNN>.json, by the person or by the hub,
          naming the result copy and its hash, the entry, the items, and the person's quotes or the policy revision and
          the answering card by path and hash with its quote.
ceiling   (v6) writes the policy's next revision, v<N>_hub_policy.json, of the same id, with the person's words naming
          the widest mode a member's session may be opened in, verbatim, appended to its person_words and ceiling_mode
          changed alone; one of plan, default, acceptEdits, auto, never one that asks nothing. The words are the
          person's alone: a ceiling is never written on words of the hub's own.
policy    (v5) prints the latest revision of hub_policy.json: the person's words, the carry rule, the list, the release
          and the ceiling mode.
status    reads the cards: for each question, whether the person agreed, what was carried, opened and answered; for each
          item of the question, the results that answer it: a result that holds nothing, or one that quotes values and
          holds only what the person released for that item (v4, hub-8); what is held, why and what it needs, from the
          latest result of each assignment of the list alone, so that what a later round answered is not reported held
          (v3, hub-5); the
          hand-overs between members that wait for the person's word; and whether the question is solved.

The exit status is 0 when what was asked was done, 1 when the command was not understood, 3 when something was refused
(and it says what), and 5 from `wait` while a session still runs. Standard library only.
"""
import datetime
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
HUB = os.path.dirname(HERE)
sys.path.insert(0, HERE)

ID_RE = re.compile(r"^[A-Za-z][A-Za-z0-9._-]{1,80}$")
ENV_RE = re.compile(r"^r([0-9]+)_envelope\.json$")
ASKS_NOTHING = ("bypassPermissions", "dontAsk")
MODES = ("default", "acceptEdits", "plan", "auto")   # the modes that ask; any other is refused (v4, hub-9)
CEILING_ORDER = ("plan", "default", "acceptEdits", "auto")   # narrowest first: a ceiling admits itself and those before it
PERSONS_OWN = re.compile(r"safety|tolerance|threshold|permission", re.I)   # what a held entry waits on that stays the person's
DIGIT_RE = re.compile(r"[0-9]")
DEFAULT_SLICE = 480


class Refused(Exception):
    pass


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def try_load(p):
    try:
        return load(p)
    except (OSError, ValueError, UnicodeDecodeError):
        return None


def write_new(p, data):
    if os.path.exists(p):
        raise Refused("%s exists; a card is never written over" % os.path.relpath(p, HUB))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "x", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return "sha256:" + h.hexdigest()


def rel(p, base=HUB):
    return os.path.relpath(os.path.abspath(p), base).replace(os.sep, "/")


def skeleton(card, ident, author):
    return {"card": card, "schema_version": "0.1", "id": ident, "revision": 1, "author": author, "created_at": now(),
            "numbers": [], "assumptions": [], "kb_refs": [], "kb_gaps": [], "case_refs": [], "case_gaps": [],
            "degraded": [], "status": "draft"}


# ---------------------------------------------------------------------------------------------------- the members

def members():
    m = try_load(os.path.join(HUB, "members.json"))
    if not isinstance(m, dict) or m.get("card") != "hub_members":
        raise Refused("members.json is not a hub_members card")
    return m


def me():
    h = members()["hub"]
    return {"agent": h["agent"], "build": h["build"]}


def member(name):
    for m in members()["members"]:
        if m["agent"] == name:
            return dict(m, path=os.path.normpath(os.path.join(HUB, m["folder"])))
    raise Refused("%s is not a member of this hub; its members are %s" % (
        name, ", ".join(x["agent"] for x in members()["members"])))


def member_of_folder(folder):
    real = os.path.realpath(folder)
    for m in members()["members"]:
        if os.path.realpath(os.path.join(HUB, m["folder"])) == real:
            return dict(m, path=os.path.normpath(os.path.join(HUB, m["folder"])))
    raise Refused("%s is the folder of no member of this hub" % folder)


def declared_agent(path):
    for relp in ("envelope/results.json", "envelope/handovers.json"):
        d = try_load(os.path.join(path, *relp.split("/")))
        if isinstance(d, dict) and isinstance(d.get("agent"), dict):
            return d["agent"]
    return None


def members_report():
    out = []
    for m in members()["members"]:
        path = os.path.normpath(os.path.join(HUB, m["folder"]))
        e = {"agent": m["agent"], "build": m["build"], "folder": m["folder"], "there": os.path.isdir(path)}
        if e["there"]:
            agent = declared_agent(path)
            t = try_load(os.path.join(path, "TEMPLATE.json")) or {}
            e["holds_this_build"] = bool(agent) and agent.get("agent") == m["agent"] and agent.get("build") == m["build"]
            e["holds"] = agent
            e["answers_assignments"] = bool(t.get("results_file")) and os.path.isfile(os.path.join(path, "src", "handover.py"))
            h = try_load(os.path.join(path, "envelope", "handovers.json")) or {}
            e["gives"] = [{"thread": g.get("thread"), "to": (g.get("to") or {}).get("agent"), "what": g.get("what")}
                          for g in h.get("gives") or []]
            e["takes"] = [{"thread": t2.get("thread"), "from": t2.get("from_agent"), "name": t2.get("name")}
                          for t2 in h.get("takes") or []]
            prm = try_load(os.path.join(path, "envelope", "parameters.json")) or {}
            e["rows"] = [{"name": r.get("name"), "unit": r.get("unit"), "holds_a_value": r.get("value") is not None,
                          "chosen_by": r.get("chosen_by"), "basis": r.get("basis"),
                          "takes_handover": isinstance(r.get("takes_handover"), dict),
                          "note": r.get("note")}
                         for r in prm.get("rows") or [] if isinstance(r, dict)]
        out.append(e)
    return out


# ---------------------------------------------------------------------------------------------------- the policy

POLICY_RE = re.compile(r"^(?:v([0-9]+)_)?hub_policy\.json$")


def policy_revisions():
    """[(revision, path)] of hub_policy.json and its later revisions v<N>_hub_policy.json, in order (v6)."""
    out = []
    for name in os.listdir(HUB):
        m = POLICY_RE.match(name)
        if m:
            out.append((int(m.group(1)) if m.group(1) else 1, os.path.join(HUB, name)))
    return sorted(out)


def policy_path():
    """The latest revision of the policy: the one the hub decides under and the bridge carries under (v6)."""
    revs = policy_revisions()
    return revs[-1][1] if revs else os.path.join(HUB, "hub_policy.json")


def policy():
    """hub_policy.json, the person's: what this hub decides by itself (v5; meta_agent/tasks/035)."""
    pol = try_load(policy_path())
    if not isinstance(pol, dict) or pol.get("card") != "hub_policy":
        raise Refused("hub_policy.json is not a hub_policy card; what this hub may decide by itself is the person's, and "
                      "without it the hub decides nothing by itself")
    if pol.get("hub") != me():
        raise Refused("hub_policy.json names another hub than members.json")
    return pol


def ceiling(mode, said):
    """The person's ceiling written after the build: the policy's next revision, the ceiling mode alone changed (v6)."""
    if mode in ASKS_NOTHING:
        raise Refused("the permission mode %s asks nothing; it is never a ceiling" % mode)
    if mode not in CEILING_ORDER:
        raise Refused("a ceiling is one of %s, not %r" % (", ".join(CEILING_ORDER), mode))
    if not isinstance(said, str) or not said.strip():
        raise Refused("a ceiling is the person's: give their words naming it, verbatim")
    pol = policy()
    if (pol.get("ceiling_mode") or {}).get("mode") == mode:
        raise Refused("the ceiling is %s already (%s)" % (mode, pol["ceiling_mode"].get("words")))
    n = pol.get("revision", 1) + 1
    today = now()[:10]
    new = dict(pol, revision=n, created_at=now(), supersedes=pol["id"],
               person_words=list(pol.get("person_words") or []) + [
                   {"words": said, "said_at": today, "recorded_in": "this hub's v%d_hub_policy.json, ceiling" % n}],
               ceiling_mode={"mode": mode, "words": said, "said_at": today})
    p = os.path.join(HUB, "v%d_hub_policy.json" % n)
    write_new(p, new)
    return p, new


# ---------------------------------------------------------------------------------------------------- the question

def questions():
    """{question id: (path, card)} at its latest revision."""
    out = {}
    for p in sorted(glob.glob(os.path.join(HUB, "question", "*.json"))):
        q = try_load(p)
        if isinstance(q, dict) and q.get("card") == "hub_question":
            have = out.get(q.get("id"))
            if have is None or q.get("revision", 1) > have[1].get("revision", 1):
                out[q["id"]] = (p, q)
    return out


def assignment_cards():
    out = {}
    for p in sorted(glob.glob(os.path.join(HUB, "assignments", "*.json"))):
        a = try_load(p)
        if isinstance(a, dict) and a.get("card") == "assignment":
            out[a["id"]] = (p, a)
    return out


def question(draft_path):
    hub = me()
    d = load(draft_path)
    words = d.get("question")
    if not isinstance(words, str) or not words.strip():
        raise Refused("the draft has no question: the person's words, verbatim")
    items = d.get("done_when") or []
    ids = []
    for it in items:
        if not isinstance(it, dict) or not ID_RE.match(str(it.get("id"))) or not str(it.get("what") or "").strip():
            raise Refused("each item of done_when has an id and says in words what must be answered")
        ids.append(it["id"])
    if not ids or len(set(ids)) != len(ids):
        raise Refused("done_when holds at least one item, each id once")
    names = {m["agent"]: m for m in members()["members"]}
    drafts = d.get("assignments") or []
    if not drafts:
        raise Refused("the draft has no assignment")
    seq = len(questions()) + 1
    qid = "q-%s-%03d" % (hub["agent"], seq)
    cards, covered = [], set()
    for a in drafts:
        to = a.get("to")
        if to not in names:
            raise Refused("an assignment goes to %r, which is not a member of this hub" % to)
        if not str(a.get("asks") or "").strip() or not str(a.get("done_when") or "").strip():
            raise Refused("the assignment to %s says in words what it asks and when it is done" % to)
        answers = a.get("answers_items") or []
        if set(answers) - set(ids):
            raise Refused("the assignment to %s answers %s, which are not items of the question" % (
                to, sorted(set(answers) - set(ids))))
        covered |= set(answers)
        returns = []
        for r in a.get("returns") or []:
            target = r.get("to")
            if r.get("card") == "result":
                if target not in (None, hub["agent"]):
                    raise Refused("a result goes to the hub, not to %r" % target)
                returns.append({"card": "result", "to": dict(hub)})
            elif r.get("card") == "handover":
                if target not in names or target == to:
                    raise Refused("a hand-over from %s goes to another member, not to %r" % (to, target))
                returns.append({"card": "handover", "to": {"agent": target, "build": names[target]["build"]}})
            else:
                raise Refused("an assignment returns a result or a hand-over, not %r" % r.get("card"))
        if not any(r["card"] == "result" for r in returns):
            raise Refused("the assignment to %s returns no result to the hub" % to)
        rnd = a.get("round", 1)
        if not isinstance(rnd, int) or isinstance(rnd, bool) or rnd < 1:
            raise Refused("an assignment's round is a whole number from one")
        aid = "as-%03d-%s-r%d" % (seq, to, rnd)
        card = skeleton("assignment", aid, hub["agent"])
        card.update({"thread": "thr-%s-%s" % (hub["agent"], to), "round": rnd, "question": qid, "from": dict(hub),
                     "to": {"agent": to, "build": names[to]["build"]}, "asks": a["asks"], "answers_items": answers,
                     "returns": returns, "done_when": a["done_when"]})
        cards.append(card)
    missing = [i for i in ids if i not in covered]
    if missing:
        raise Refused("no assignment answers the items %s of the question" % missing)
    if len({c["id"] for c in cards}) != len(cards):
        raise Refused("two assignments go to one member in one round; say it as one assignment")
    for c in cards:
        if not ID_RE.match(c["id"]) or not ID_RE.match(c["thread"]):
            raise Refused("%s cannot be an id or a thread" % c["id"])
    q = skeleton("hub_question", qid, hub["agent"])
    q.update({"question": words, "done_when": items, "assignments": [c["id"] for c in cards]})
    write_new(os.path.join(HUB, "question", qid + ".json"), q)
    for c in cards:
        write_new(os.path.join(HUB, "assignments", c["id"] + ".json"), c)
    return q, cards


def agree(qid, words):
    qs = questions()
    if qid not in qs:
        raise Refused("%s is no question of this hub" % qid)
    path, q = qs[qid]
    if isinstance(q.get("agreed"), dict):
        raise Refused("the person agreed to %s already: %s" % (qid, q["agreed"].get("words")))
    if not isinstance(words, str) or not words.strip():
        raise Refused("give the person's words agreeing to the list, verbatim")
    n = q.get("revision", 1) + 1
    new = dict(q, revision=n, created_at=now(), agreed={"words": words, "at": now()})
    base = re.sub(r"^v[0-9]+_", "", os.path.basename(path))
    out = os.path.join(HUB, "question", "v%d_%s" % (n, base))
    write_new(out, new)
    return out, new


def told_dir():
    return os.path.join(sessions_dir(), "told")


def the_list(q):
    cards = assignment_cards()
    return [{"id": aid, "to": cards[aid][1]["to"]["agent"], "asks": cards[aid][1]["asks"],
             "answers_items": cards[aid][1]["answers_items"], "returns": cards[aid][1]["returns"],
             "done_when": cards[aid][1]["done_when"]} for aid in q.get("assignments") or [] if aid in cards]


def tell(qid):
    """Tell the person the list of a question the hub goes ahead with, where the policy's list is tell_and_go (v5)."""
    if policy().get("list") != "tell_and_go":
        raise Refused("this hub's policy asks the person once for each list (ask_once): show them the list and record "
                      "their words with agree")
    qs = questions()
    if qid not in qs:
        raise Refused("%s is no question of this hub" % qid)
    q = qs[qid][1]
    if isinstance(q.get("agreed"), dict):
        raise Refused("the list of %s stands agreed already" % qid)
    stopped(qid)
    p = os.path.join(told_dir(), qid + ".json")
    record = {"question": qid, "question_revision": q.get("revision", 1), "list": the_list(q), "told_at": now(),
              "policy": "hub_policy.json", "note": "the hub told the person this list, and goes ahead with it unless they "
                                                    "stop it (the person, 2026-12-01, 'Yes, as recommended')"}
    write_new(p, record)
    return p, record


def go(qid):
    """The hub's going ahead with a list it told the person, where its policy says tell_and_go (v5)."""
    if policy().get("list") != "tell_and_go":
        raise Refused("this hub's policy asks the person once for each list (ask_once); the hub goes ahead with none of "
                      "its own")
    qs = questions()
    if qid not in qs:
        raise Refused("%s is no question of this hub" % qid)
    path, q = qs[qid]
    if isinstance(q.get("agreed"), dict):
        raise Refused("the list of %s stands agreed already" % qid)
    told = try_load(os.path.join(told_dir(), qid + ".json"))
    if not isinstance(told, dict) or not told.get("told_at"):
        raise Refused("the hub has not told the person the list of %s; tell it first (tell), then go ahead" % qid)
    if told.get("list") != the_list(q):
        raise Refused("the list of %s is not the list the hub told the person" % qid)
    stopped(qid)
    n = q.get("revision", 1) + 1
    new = dict(q, revision=n, created_at=now(), agreed={"by": "hub", "policy": "hub_policy.json", "told_at": told["told_at"]})
    base = re.sub(r"^v[0-9]+_", "", os.path.basename(path))
    out = os.path.join(HUB, "question", "v%d_%s" % (n, base))
    write_new(out, new)
    return out, new


def stop(qid, said):
    """The person's words stopping a question, as its next revision's stopped (v6): later revisions keep it, and
    nothing of it is carried, opened or written as a round after them."""
    qs = questions()
    if qid not in qs:
        raise Refused("%s is no question of this hub" % qid)
    if not isinstance(said, str) or not said.strip():
        raise Refused("give the person's words stopping it, verbatim")
    path, q = qs[qid]
    if isinstance(q.get("stopped"), dict):
        raise Refused("the person stopped %s already: %s" % (qid, q["stopped"].get("words")))
    n = q.get("revision", 1) + 1
    new = dict(q, revision=n, created_at=now(), stopped={"words": said, "at": now()})
    base = re.sub(r"^v[0-9]+_", "", os.path.basename(path))
    out = os.path.join(HUB, "question", "v%d_%s" % (n, base))
    write_new(out, new)
    return out, new


def stopped(qid):
    q = questions().get(qid)
    if q and isinstance(q[1].get("stopped"), dict):
        raise Refused("the person stopped %s: %s" % (qid, q[1]["stopped"].get("words")))


def words(qid, said):
    """The person's words after the agreement, appended verbatim in the question's next revision (v2, hub-3)."""
    qs = questions()
    if qid not in qs:
        raise Refused("%s is no question of this hub" % qid)
    path, q = qs[qid]
    if not isinstance(q.get("agreed"), dict):
        raise Refused("the person has not agreed to the list of %s; their words go into the question before it, and the "
                      "list is shown to them again" % qid)
    if not isinstance(said, str) or not said.strip():
        raise Refused("give the person's words, verbatim")
    n = q.get("revision", 1) + 1
    new = dict(q, revision=n, created_at=now(), person_words=list(q.get("person_words") or []) + [{"at": now(), "words": said}])
    base = re.sub(r"^v[0-9]+_", "", os.path.basename(path))
    out = os.path.join(HUB, "question", "v%d_%s" % (n, base))
    write_new(out, new)
    return out, new


def question_revisions(qid):
    """{revision: card} of every revision of a question this hub holds."""
    out = {}
    for p in sorted(glob.glob(os.path.join(HUB, "question", "*.json"))):
        q = try_load(p)
        if isinstance(q, dict) and q.get("card") == "hub_question" and q.get("id") == qid:
            out[q.get("revision", 1)] = q
    return out


def rounds_of(item):
    """[(path, card)] of the list item and every later round that carries it on, in round order."""
    return sorted([(p, a) for p, a in assignment_cards().values() if (a.get("list_item") or a.get("id")) == item],
                  key=lambda x: x[1].get("round", 1))


def next_round(item, quotes, asks):
    cards = assignment_cards()
    if item not in cards or cards[item][1].get("list_item"):
        raise Refused("%s is no assignment of the agreed list of this hub; name the list item itself" % item)
    first = cards[item][1]
    stopped(first["question"])
    revs = question_revisions(first["question"])
    if not any(item in (q.get("assignments") or []) and isinstance(q.get("agreed"), dict) for q in revs.values()):
        raise Refused("the person has not agreed to the list that holds %s" % item)
    if not isinstance(asks, str) or not asks.strip():
        raise Refused("say in words what this round asks, with --asks: a round asks what the session says it asks now, "
                      "not what an earlier round asked (hub-6)")
    if DIGIT_RE.search(asks):
        raise Refused("what a round asks carries no digit: a number reaches the member only in a quote of the person's "
                      "words (--quote)")
    chain = rounds_of(item)
    m = member(first["to"]["agent"])
    carried = [(c, carries_of(c["id"])) for _, c in chain]
    carried = [(c, done) for c, done in carried if done]
    if carried:
        # a round after one that was carried waits for the member's answer to it (v2); a round not yet carried is
        # superseded by this one (v3, hub-7)
        last, done = carried[-1]
        env = rel(done[-1][0], m["path"])
        if not any((r.get("answers") or {}).get("envelope") == env for _, r in results_of(m["path"], me())):
            raise Refused("the member has not answered %s yet; a next round is written only after it answered" % env)
    out_quotes = []
    for rev, idx, text in quotes:
        try:
            rev, idx = int(rev), int(idx)
        except ValueError:
            raise Refused("a quote names a question revision and an index as whole numbers")
        said = ((revs.get(rev) or {}).get("person_words") or [])
        if not (0 <= idx < len(said)) or not isinstance(text, str) or not text or text not in said[idx].get("words", ""):
            raise Refused("%r does not stand in the person's words %d of revision %d of %s" % (text, idx, rev, first["question"]))
        out_quotes.append({"question_revision": rev, "index": idx, "quote": text})
    rnd = max(c.get("round", 1) for _, c in chain) + 1
    aid = re.sub(r"-r[0-9]+$", "", item) + "-r%d" % rnd
    card = skeleton("assignment", aid, me()["agent"])
    for k in ("thread", "question", "from", "to", "answers_items", "returns", "done_when"):
        card[k] = first[k]
    card.update({"asks": asks.strip(), "round": rnd, "list_item": item})
    if out_quotes:
        card["quotes"] = out_quotes
    p = os.path.join(HUB, "assignments", aid + ".json")
    write_new(p, card)
    return p, card


def latest_round(aid):
    """The id of the latest round of the list item the assignment belongs to (v3, hub-7)."""
    cards = assignment_cards()
    item = cards[aid][1].get("list_item") or aid
    return rounds_of(item)[-1][1]["id"]


def waits_for_handover(m):
    """What the member takes from another member of this hub and has not received yet (v2, hub-1)."""
    names = {x["agent"] for x in members()["members"]}
    h = try_load(os.path.join(m["path"], "envelope", "handovers.json")) or {}
    out = []
    for t in h.get("takes") or []:
        if t.get("from_agent") not in names or t.get("from_agent") == m["agent"]:
            continue
        crossed = [p for p, e in envelopes(m["path"], t.get("thread")) if (e.get("payload") or {}).get("card") == "handover"]
        if not crossed:
            out.append("%s over %s from %s" % (t.get("name"), t.get("thread"), t.get("from_agent")))
    return out


# ---------------------------------------------------------------------------------------------------- carrying

def envelopes(folder, thread=None):
    """[(path, envelope)] under folder/inbox/, in round order."""
    out = []
    for p in glob.glob(os.path.join(folder, "inbox", thread or "*", "r*_envelope.json")):
        e = try_load(p)
        if isinstance(e, dict):
            out.append((p, e))
    return sorted(out, key=lambda x: (os.path.dirname(x[0]), int(ENV_RE.match(os.path.basename(x[0])).group(1))))


def carries_of(aid):
    """[(envelope path, envelope)] that carried the assignment into its member, in round order."""
    cards = assignment_cards()
    if aid not in cards:
        raise Refused("%s is no assignment of this hub" % aid)
    a = cards[aid][1]
    m = member(a["to"]["agent"])
    return [(p, e) for p, e in envelopes(m["path"], a["thread"])
            if (e.get("payload") or {}).get("card") == "assignment" and (e.get("payload") or {}).get("id") == aid]


def results_of(member_path, hub):
    out = []
    for p in sorted(glob.glob(os.path.join(member_path, "outbox", "result-*.json"))):
        r = try_load(p)
        if isinstance(r, dict) and r.get("card") == "result" and r.get("to") == hub:
            out.append((p, r))
    return out


def carry(aid, session, again=False):
    import bridge
    cards = assignment_cards()
    if aid not in cards:
        raise Refused("%s is no assignment of this hub" % aid)
    path, a = cards[aid]
    stopped(a.get("question"))
    m = member(a["to"]["agent"])
    latest = latest_round(aid)
    if latest != aid:
        raise Refused("%s is superseded by %s, a later round of the same list item; carry that one (hub-7)" % (aid, latest))
    waiting = sorted(set(waits_for_handover(m)))
    if waiting:
        raise Refused("%s takes %s, which has not crossed into its inbox: its assignment is carried once the person has "
                      "let the hand-over cross" % (m["agent"], "; ".join(waiting)))
    done = carries_of(aid)
    if done and not again:
        raise Refused("%s was carried already (%s); --again carries it once more as the next round of its thread" % (
            aid, rel(done[-1][0])))
    if again:
        if not done:
            raise Refused("%s has not been carried yet; carry it without --again" % aid)
        last = rel(done[-1][0], m["path"])
        if not any((r.get("answers") or {}).get("envelope") == last for _, r in results_of(m["path"], me())):
            raise Refused("the member has not answered %s yet; it is carried again only after it answered" % last)
    try:
        env, payload = bridge.carry(path, m["path"], "hub", {"by": "hub", "session": session}, trigger="hub")
    except bridge.Refused as e:
        raise Refused("the bridge refused: %s" % e)
    return pointer(m, env, payload)


def pointer(m, env, payload):
    e = load(env)
    return {"member": m["agent"], "folder": m["folder"], "thread": e["thread"], "round": e["round"],
            "card": rel(payload, m["path"]), "sha256": e["payload"]["sha256"], "envelope": rel(env, m["path"])}


def brief(aid):
    done = carries_of(aid)
    if not done:
        raise Refused("%s has not been carried; carry it first" % aid)
    a = assignment_cards()[aid][1]
    m = member(a["to"]["agent"])
    env_path, e = done[-1]
    p = pointer(m, env_path, os.path.join(os.path.dirname(env_path), e["payload"]["file"]))
    return ("Your assignment from %s is %s (%s), carried with %s.\n" % (me()["agent"], p["card"], p["sha256"], p["envelope"]),
            p)


def collect(session):
    import bridge
    hub = me()
    carried = {(e.get("payload") or {}).get("id") for _, e in envelopes(HUB)}
    mine = {aid: a for aid, (_, a) in assignment_cards().items()}
    out = []
    for m in members()["members"]:
        path = os.path.normpath(os.path.join(HUB, m["folder"]))
        for p, r in results_of(path, hub):
            if r.get("id") in carried:
                continue
            aid = (r.get("answers") or {}).get("assignment")
            if aid not in mine or (mine[aid].get("to") or {}).get("agent") != m["agent"]:
                out.append({"result": rel(p), "refused": "it answers %r, which is no assignment of this hub to %s" % (
                    aid, m["agent"])})
                continue
            try:
                env, payload = bridge.carry(p, HUB, "hub", {"by": "hub", "session": session}, trigger="hub")
            except bridge.Refused as e:
                out.append({"result": rel(p), "refused": str(e)})
                continue
            out.append({"result": rel(p), "carried": rel(payload), "envelope": rel(env), "state": r.get("state")})
    return out


def handover(card, to, session, words):
    import bridge
    card = os.path.abspath(card)
    if os.path.basename(os.path.dirname(card)) != "outbox":
        raise Refused("%s is not a card in a member's outbox/" % card)
    src = member_of_folder(os.path.dirname(os.path.dirname(card)))
    dst = member(to)
    h = try_load(card)
    if not isinstance(h, dict) or h.get("card") != "handover":
        raise Refused("%s is not a hand-over card" % rel(card))
    if (h.get("from") or {}).get("agent") != src["agent"]:
        raise Refused("the hand-over says it is from %r, and it stands in %s's outbox" % ((h.get("from") or {}).get("agent"),
                                                                                         src["agent"]))
    if h.get("to") != {"agent": dst["agent"], "build": dst["build"]}:
        raise Refused("the hand-over goes to %s, and the member %s is build %s" % (json.dumps(h.get("to")), dst["agent"],
                                                                                    dst["build"]))
    if words is None:
        # v5: on the hub's trigger under the person's rule, which the bridge computes with src/hub_rules.py
        pol = policy()
        failures = rule_failures(h, dst["path"])
        if failures:
            return {"held": True, "ask": ask_person(card, h, src, dst, failures)}
        try:
            env, payload = bridge.carry(card, dst["path"], "hub", {"by": "hub", "session": session}, trigger="hub",
                                        policy=policy_path())
        except bridge.Refused as e:
            raise Refused("the bridge refused: %s" % e)
        return {"carried": rel(payload), "envelope": rel(env), "from": src["agent"], "to": dst["agent"],
                "on": "the hub's trigger, under %s (%s)" % (rel(policy_path()), pol.get("id")),
                "conditions": list((pol.get("carry") or {}).get("conditions") or [])}
    if not isinstance(words, str) or not words.strip():
        raise Refused("a hand-over the hub does not carry under its policy crosses only on the person's word: give their "
                      "words for this crossing, verbatim")
    try:
        env, payload = bridge.carry(card, dst["path"], "human", {"by": "session", "session": session, "words": words},
                                    trigger="human")
    except bridge.Refused as e:
        raise Refused("the bridge refused: %s" % e)
    return {"carried": rel(payload), "envelope": rel(env), "from": src["agent"], "to": dst["agent"], "on": "the person's word"}


def rule_failures(card, receiver):
    """What of the person's rule does not hold for a hand-over into `receiver`, as src/hub_rules.py computes it (v5)."""
    import hub_rules
    pol = policy()
    if sorted((pol.get("carry") or {}).get("conditions") or []) != sorted(hub_rules.RULE_CONDITIONS):
        raise Refused("hub_policy.json's rule is not the person's four conditions %s" % (list(hub_rules.RULE_CONDITIONS),))
    return hub_rules.carry_rule_failures(card, receiver, hub_rules.registry_of(receiver))


def asks_dir():
    return os.path.join(sessions_dir(), "asks")


def ask_person(card_path, h, src, dst, failures):
    """A hand-over the rule does not pass: held, and put to the person quoting the card and what failed (v5)."""
    for p in sorted(glob.glob(os.path.join(asks_dir(), "ask-*.json"))):
        a = try_load(p)
        if isinstance(a, dict) and a.get("handover") == rel(card_path) and a.get("sha256") == sha256_file(card_path):
            return dict(a, file=rel(p))
    os.makedirs(asks_dir(), exist_ok=True)
    n = 1
    while os.path.exists(os.path.join(asks_dir(), "ask-%d.json" % n)):
        n += 1
    # not a card: the record names the hand-over and quotes what it carries, for the hub to put to the person
    record = {"ask": n, "handover": rel(card_path), "sha256": sha256_file(card_path), "handover_id": h.get("id"),
              "thread": h.get("thread"), "from_agent": src["agent"], "to_agent": dst["agent"],
              "handover_status": h.get("status"),
              "quoted": [{k: x.get(k) for k in ("name", "value", "unit", "grade", "source")}
                         for x in h.get("numbers") or [] if isinstance(x, dict)],
              "failed": failures, "otherwise": "hold_and_ask", "written_at": now(),
              "asks": "the hub's rule does not hold for this hand-over, so the hub does not carry it; it crosses on the "
                      "person's word for this crossing (handover --words)"}
    p = os.path.join(asks_dir(), "ask-%d.json" % n)
    write_new(p, record)
    return dict(record, file=rel(p))


# ---------------------------------------------------------------------------------------------------- sessions

def sessions_dir():
    return os.path.join(HUB, "sessions")


def session_records():
    out = []
    for p in sorted(glob.glob(os.path.join(sessions_dir(), "*.session.json"))):
        s = try_load(p)
        if isinstance(s, dict):
            ended = try_load(p[:-len(".session.json")] + ".ended.json")
            out.append((p, s, ended))
    return out


def open_session(aid, model, effort, mode, words):
    if mode in ASKS_NOTHING:
        raise Refused("the permission mode %s asks nothing; a member's session is never opened in it" % mode)
    if mode is not None and mode not in MODES:
        raise Refused("the permission mode %r is not one this hub knows to ask (%s); a member's session is opened only "
                      "in one of them" % (mode, ", ".join(MODES)))
    ceiling = policy().get("ceiling_mode")
    if ceiling is None:
        # no ceiling written: the model, the effort and the mode are the person's, as in v4
        for k, v in (("model", model), ("effort", effort), ("permission mode", mode), ("person's words", words)):
            if not isinstance(v, str) or not v.strip():
                raise Refused("hub_policy.json writes no ceiling_mode, so the %s of a member's session is the person's: "
                              "ask them, and give it with --words quoting them" % k)
        chosen_by = {"by": "the person", "words": words}
    else:
        top = ceiling.get("mode") if isinstance(ceiling, dict) else None
        if top not in CEILING_ORDER:
            raise Refused("hub_policy.json's ceiling_mode %r is no mode this hub knows to ask; the person writes it" % (top,))
        for k, v in (("model", model), ("effort", effort), ("permission mode", mode)):
            if not isinstance(v, str) or not v.strip():
                raise Refused("give the %s of the member's session: the hub chooses it, the mode at or below the "
                              "person's ceiling %s" % (k, top))
        if CEILING_ORDER.index(mode) > CEILING_ORDER.index(top):
            raise Refused("the permission mode %s is above the ceiling %s the person wrote for this hub (%s); a member's "
                          "session is opened at or below it, or the person widens it" % (mode, top, ceiling.get("words")))
        chosen_by = {"by": "hub", "ceiling": top, "ceiling_words": ceiling.get("words"), "policy": rel(policy_path())}
        if isinstance(words, str) and words.strip():
            chosen_by["words"] = words
    text, p = brief(aid)
    stopped(assignment_cards()[aid][1].get("question"))
    env_rel = p["envelope"]
    for _, s, _ in session_records():
        if s.get("member") == p["member"] and s.get("envelope") == env_rel:
            raise Refused("a session was opened for %s already (%s)" % (env_rel, s.get("name")))
    exe = shutil.which("claude")
    if not exe:
        raise Refused("no command-line claude on this computer's PATH: putting it there is the person's step")
    m = member(p["member"])
    os.makedirs(sessions_dir(), exist_ok=True)
    n = 1
    while os.path.exists(os.path.join(sessions_dir(), "%s-%d.session.json" % (p["member"], n))):
        n += 1
    name = "%s-%d" % (p["member"], n)
    base = os.path.join(sessions_dir(), name)
    with open(base + ".brief.txt", "x", encoding="utf-8", newline="\n") as f:
        f.write(text)
    cmd = [exe, "-p", "--output-format", "json", "--permission-mode", mode, "--model", model, "--effort", effort]
    # fresh: the variables this session's application gave it (CLAUDE...) are not passed on, so the member's session
    # is the member folder's own and not a part of this one
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}
    with open(base + ".brief.txt", "rb") as fin, open(base + ".out.json", "wb") as fout, open(base + ".err.txt", "wb") as ferr:
        proc = subprocess.Popen(cmd, cwd=m["path"], stdin=fin, stdout=fout, stderr=ferr, start_new_session=True, env=env)
    record = {"name": name, "member": p["member"], "folder": p["folder"], "assignment": aid, "envelope": env_rel,
              "assignment_copy": p["card"], "sha256": p["sha256"], "pid": proc.pid, "command": ["claude"] + cmd[1:],
              "model": model, "effort": effort, "permission_mode": mode, "words": words, "chosen_by": chosen_by,
              "started_at": now(),
              "brief": rel(base + ".brief.txt"), "out": rel(base + ".out.json")}
    write_new(base + ".session.json", record)
    return record


def alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    try:
        done, _ = os.waitpid(pid, os.WNOHANG)    # a child of this process that ended is reaped here
        return done == 0
    except ChildProcessError:
        return True


def ended_record(path, s):
    out = try_load(os.path.join(HUB, *s["out"].split("/")))
    said = out.get("result") if isinstance(out, dict) else None
    e = {"name": s["name"], "ended_seen_at": now(), "session_id": out.get("session_id") if isinstance(out, dict) else None,
         "is_error": out.get("is_error") if isinstance(out, dict) else None,
         "said_first_line": (said.strip().splitlines()[0] if isinstance(said, str) and said.strip() else None)}
    write_new(path[:-len(".session.json")] + ".ended.json", e)
    return e


def wait(slice_s=DEFAULT_SLICE):
    deadline = time.time() + slice_s
    while True:
        running, out = [], []
        for p, s, ended in session_records():
            if ended is None and not alive(s["pid"]):
                ended = ended_record(p, s)
            if ended is None:
                running.append(s["name"])
            out.append({"name": s["name"], "member": s["member"], "envelope": s["envelope"],
                        "state": "running" if ended is None else "ended", "ended": ended})
        if not running or time.time() >= deadline:
            return out, running
        time.sleep(5)


# ---------------------------------------------------------------------------------------------------- status

def results_here():
    """{result id: {copy, envelope, unchanged, card}} for each result the bridge carried into this hub's inbox/."""
    inbox = {}
    for p, e in envelopes(HUB):
        pl = e.get("payload") or {}
        if pl.get("card") == "result":
            r = try_load(os.path.join(os.path.dirname(p), pl.get("file", "")))
            same = os.path.isfile(os.path.join(os.path.dirname(p), pl.get("file", ""))) and \
                sha256_file(os.path.join(os.path.dirname(p), pl.get("file", ""))) == pl.get("sha256")
            if isinstance(r, dict):
                inbox[r["id"]] = {"copy": rel(os.path.join(os.path.dirname(p), pl["file"])), "envelope": rel(p),
                                  "unchanged": same, "card": r}
    return inbox


def releases_dir():
    return os.path.join(HUB, "releases")


def releases():
    """{(result copy, held index): release} of every hub_release card in releases/ (v6), by the person or the hub."""
    out = {}
    for p in sorted(glob.glob(os.path.join(releases_dir(), "*.json"))):
        r = try_load(p)
        if isinstance(r, dict) and r.get("card") == "hub_release" and isinstance(r.get("held_index"), int):
            out[((r.get("result") or {}).get("path"), r["held_index"])] = dict(r, file=rel(p))
    return out


def release_card(b, held, held_index, aid, a, items, by, extra):
    """Write a hub_release card in releases/ (v6) and return (path, card)."""
    os.makedirs(releases_dir(), exist_ok=True)
    n = 1
    while os.path.exists(os.path.join(releases_dir(), "rel-%s-%03d.json" % (me()["agent"], n))):
        n += 1
    ident = "rel-%s-%03d" % (me()["agent"], n)
    card = {"card": "hub_release", "schema_version": "0.1", "id": ident, "revision": 1, "author": me()["agent"],
            "created_at": now(), "numbers": [], "degraded": [], "status": "draft", "hub": me(),
            "result": {"path": b["copy"], "id": b["card"].get("id"),
                       "sha256": sha256_file(os.path.join(HUB, *b["copy"].split("/")))},
            "question": a["question"], "held_index": held_index, "held": held[held_index], "items": items, "by": by}
    card.update(extra)
    p = os.path.join(releases_dir(), ident + ".json")
    write_new(p, card)
    return p, card


def release(copy, held_index, quotes, items, answered_by=None, card_quote=None):
    """The person's release of one held entry of a result carried here, for some items of its assignment (v4, hub-8);
    or, with answered_by (v5), the hub's release of an entry another card answers, where its policy says so."""
    here = {v["copy"]: v for v in results_here().values()}
    copy = rel(os.path.join(HUB, copy)) if not os.path.isabs(copy) else rel(copy)
    if copy not in here:
        raise Refused("%s is no result the bridge carried into this hub's inbox/" % copy)
    b = here[copy]
    if not b["unchanged"]:
        raise Refused("%s is not the bytes its envelope states; it is not released, and not read" % copy)
    held = b["card"].get("held") or []
    try:
        held_index = int(held_index)
    except (TypeError, ValueError):
        raise Refused("--held names the index of the entry in the result's held, a whole number")
    if not 0 <= held_index < len(held):
        raise Refused("%s holds %d entr%s; there is no entry %d" % (copy, len(held), "y" if len(held) == 1 else "ies", held_index))
    if (copy, held_index) in releases():
        raise Refused("the person released that entry already: %s" % releases()[(copy, held_index)]["file"])
    aid = (b["card"].get("answers") or {}).get("assignment")
    cards = assignment_cards()
    if aid not in cards:
        raise Refused("%s answers %r, which is no assignment of this hub" % (copy, aid))
    a = cards[aid][1]
    own = a.get("answers_items") or []
    items = list(items) or list(own)
    if set(items) - set(own):
        raise Refused("the assignment answers %s; %s are not among them" % (own, sorted(set(items) - set(own))))
    if answered_by is not None:
        return release_by_card(copy, b, held, held_index, aid, a, items, answered_by, card_quote)
    if not quotes:
        raise Refused("a release quotes the person's words that release the entry (--quote): only the person releases "
                      "what is held, and `words` records their words in the question first")
    revs = question_revisions(a["question"])
    out_quotes = []
    for rev, idx, text in quotes:
        try:
            rev, idx = int(rev), int(idx)
        except ValueError:
            raise Refused("a quote names a question revision and an index as whole numbers")
        said = ((revs.get(rev) or {}).get("person_words") or [])
        if not (0 <= idx < len(said)) or not isinstance(text, str) or not text or text not in said[idx].get("words", ""):
            raise Refused("%r does not stand in the person's words %d of revision %d of %s" % (text, idx, rev, a["question"]))
        out_quotes.append({"question_revision": rev, "index": idx, "quote": text})
    return release_card(b, held, held_index, aid, a, items, "person", {
        "quotes": out_quotes, "note": "the person released this held entry for these items in the words quoted; the "
                                      "result's card is unchanged, and what it holds is still held by the member"})


def strings_of(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            for t in strings_of(v):
                yield t
    elif isinstance(x, list):
        for v in x:
            for t in strings_of(v):
                yield t


def answering_card(path, holder, qid):
    """(card, what it is) for a card that may answer a held entry of `holder` (v5): a revision of the question in this
    hub's question/, or a card the bridge carried into this hub's or a member's inbox/<thread>/, the bytes its envelope
    states, from a member other than the holder. Raises Refused otherwise."""
    path = os.path.abspath(os.path.join(HUB, path)) if not os.path.isabs(path) else os.path.abspath(path)
    c = try_load(path)
    if not isinstance(c, dict):
        raise Refused("%s is no card" % rel(path))
    if os.path.dirname(path) == os.path.join(HUB, "question"):
        if c.get("card") != "hub_question" or c.get("id") != qid:
            raise Refused("%s is not a revision of the question %s" % (rel(path), qid))
        return c, "a value the person gave, in their words in revision %s of %s" % (c.get("revision"), qid)
    here, thread = os.path.dirname(path), os.path.basename(os.path.dirname(path))
    folder = os.path.dirname(os.path.dirname(here))
    if c.get("card") == "bridge_envelope":
        return answering_envelope(path, c, here, folder)
    if os.path.basename(os.path.dirname(here)) != "inbox" or thread != c.get("thread"):
        raise Refused("%s is neither a revision of the question nor a card carried into an inbox/<thread>/" % rel(path))
    if os.path.realpath(folder) != os.path.realpath(HUB):
        member_of_folder(folder)
    envs = [e for _, e in envelopes(folder, thread) if (e.get("payload") or {}).get("file") == os.path.basename(path)]
    if not envs or envs[-1]["payload"].get("sha256") != sha256_file(path):
        raise Refused("%s is not the bytes an envelope beside it states; it answers nothing" % rel(path))
    frm = (c.get("from") or {}).get("agent") if isinstance(c.get("from"), dict) else None
    if frm not in {m["agent"] for m in members()["members"]} or frm == holder:
        raise Refused("%s is from %r: a card that answers a held entry is another member's" % (rel(path), frm))
    return c, "another member's card, %s's %s %s" % (frm, c.get("card"), c.get("id"))


def answering_envelope(path, env, here, folder):
    """(envelope, what it is) for the envelope of a hand-over's carry, which answers an entry waiting on that carry
    (v7, hub-11): in a member's inbox/<thread>/, its payload a hand-over beside it with the bytes it states, carried on
    the person's word or on the hub's trigger under one of this hub's policy revisions. Raises Refused otherwise."""
    if os.path.basename(os.path.dirname(here)) != "inbox" or env.get("thread") != os.path.basename(here):
        raise Refused("%s is not an envelope in an inbox/<thread>/" % rel(path))
    m = member_of_folder(folder)
    pl = env.get("payload") or {}
    pp = os.path.join(here, str(pl.get("file") or ""))
    if pl.get("card") != "handover" or not os.path.isfile(pp) or sha256_file(pp) != pl.get("sha256"):
        raise Refused("%s carried %r, not a hand-over beside it with the bytes it states; it answers no carry" % (
            rel(path), pl.get("card")))
    if env.get("trigger") == "hub":
        rp = os.path.normpath(os.path.join(folder, *str((env.get("rule") or {}).get("policy") or "").split("/")))
        if os.path.realpath(os.path.dirname(rp)) != os.path.realpath(HUB) or not POLICY_RE.match(os.path.basename(rp)):
            raise Refused("%s was carried on the hub's trigger under no policy of this hub" % rel(path))
        how = "under %s" % os.path.basename(rp)
    elif env.get("trigger") == "human":
        how = "on the person's word"
    else:
        raise Refused("%s names no trigger it was carried on" % rel(path))
    return env, "the envelope of the carry of %s's hand-over %s into %s, %s" % (
        (env.get("from") or {}).get("agent"), pl.get("id"), m["agent"], how)


def release_by_card(copy, b, held, held_index, aid, a, items, answered_by, card_quote):
    """The hub's release of a held entry another card answers, naming and quoting that card (v5; the person,
    2026-12-01, 'Yes, as recommended')."""
    pol = policy()
    if pol.get("release") != "answered_by_card":
        raise Refused("this hub's policy says only the person releases what is held (person_only); show them the entry "
                      "and record their words")
    entry = held[held_index]
    said = " ".join(str(entry.get(k) or "") for k in ("what", "reason", "needs"))
    if PERSONS_OWN.search(said):
        raise Refused("the entry waits on %r, which stays the person's: a safety value, a tolerance, a threshold or a "
                      "permission is never released by the hub" % PERSONS_OWN.search(said).group(0))
    holder = (b["card"].get("from") or {}).get("agent")
    card, what = answering_card(answered_by, holder, a["question"])
    if not isinstance(card_quote, str) or not card_quote.strip():
        raise Refused("a release by the hub quotes the words of the card that answer the entry (--quote)")
    if not any(card_quote in t for t in strings_of(card)):
        raise Refused("%r does not stand in %s" % (card_quote, rel(os.path.join(HUB, answered_by))))
    src = os.path.abspath(os.path.join(HUB, answered_by)) if not os.path.isabs(answered_by) else answered_by
    return release_card(b, held, held_index, aid, a, items, "hub", {
        "policy": {"path": rel(policy_path()), "id": pol.get("id"), "sha256": sha256_file(policy_path())},
        "answered_by": {"path": rel(src), "id": card.get("id"), "sha256": sha256_file(src), "quote": card_quote},
        "note": "the hub released this held entry under its policy (release: answered_by_card), %s answering it in the "
                "words quoted; the result's card is unchanged, and what it holds is still held by the member" % what})


def answers_item(b, item, rels):
    """Whether a result carried here answers an item: it is the bytes its envelope states, and it holds nothing, or it
    quotes values and every entry it holds the person released for that item (v4, hub-8)."""
    c = b["card"]
    if not b["unchanged"]:
        return False
    if c.get("state") == "answered":
        return True
    if c.get("state") != "partly_held":
        return False
    return all(item in ((rels.get((b["copy"], i)) or {}).get("items") or []) for i in range(len(c.get("held") or [])))


def status():
    hub = me()
    inbox = results_here()
    rels = releases()
    cards = assignment_cards()
    sessions = session_records()
    out = {"hub": hub, "questions": [], "handovers": []}
    for qid, (qpath, q) in sorted(questions().items()):
        entry = {"id": qid, "card": rel(qpath), "question": q.get("question"),
                 "agreed": q.get("agreed"), "person_words": q.get("person_words") or [], "assignments": [], "items": [],
                 "held": [], "released": []}
        for aid in q.get("assignments") or []:
            if aid not in cards:
                entry["assignments"].append({"id": aid, "missing": True})
                continue
            a = cards[aid][1]
            m = member(a["to"]["agent"])
            ids = [c["id"] for _, c in rounds_of(aid)]
            carried = [rel(p, m["path"]) for x in ids for p, _ in carries_of(x)]
            written = [rel(p, m["path"]) for p, r in results_of(m["path"], hub) if (r.get("answers") or {}).get("assignment") in ids]
            back = [dict(v, id=k) for k, v in inbox.items() if (v["card"].get("answers") or {}).get("assignment") in ids]
            opened = [{"name": s["name"], "envelope": s["envelope"], "state": "ended" if ended else "running"}
                      for _, s, ended in sessions if s.get("assignment") in ids]
            entry["assignments"].append({
                "id": aid, "rounds": ids, "waits_for_handover": waits_for_handover(m),
                "to": a["to"]["agent"], "asks": a.get("asks"), "answers_items": a.get("answers_items"),
                "returns": a.get("returns"), "carried": carried, "sessions": opened, "results_written": written,
                "results_here": [{"id": b["id"], "copy": b["copy"], "state": b["card"].get("state"),
                                  "unchanged": b["unchanged"], "answers_envelope": (b["card"].get("answers") or {}).get("envelope")}
                                 for b in back]})
            # what is held is read off the latest result here alone: a later round's answer replaces an earlier one's
            # (v3, hub-5)
            latest = max(back, key=lambda b: (b["card"].get("round") or 0)) if back else None
            entry["assignments"][-1]["latest_result"] = latest["copy"] if latest else None
            entry["assignments"][-1]["superseded_rounds"] = [x for x in ids if x != ids[-1] and not any(
                True for _ in carries_of(x))]
            for i, h in enumerate((latest["card"].get("held") or []) if latest else []):
                r = rels.get((latest["copy"], i))
                if r:
                    entry["released"].append(dict(h, by=a["to"]["agent"], result=latest["copy"], for_items=r["items"],
                                                  quotes=r.get("quotes") or [], release=r["file"],
                                                  released_by=r.get("by"), answered_by=r.get("answered_by")))
                else:
                    entry["held"].append(dict(h, by=a["to"]["agent"], result=latest["copy"]))
        for it in q.get("done_when") or []:
            by = []
            for a_entry in entry["assignments"]:
                if it["id"] not in (a_entry.get("answers_items") or []):
                    continue
                for b in a_entry.get("results_here") or []:
                    if answers_item(inbox[b["id"]], it["id"], rels):
                        by.append(b["copy"])
            entry["items"].append({"id": it["id"], "what": it["what"], "answered_by": by})
        entry["solved"] = bool(entry["items"]) and all(i["answered_by"] for i in entry["items"])
        out["questions"].append(entry)
    for m in members()["members"]:
        path = os.path.normpath(os.path.join(HUB, m["folder"]))
        for p in sorted(glob.glob(os.path.join(path, "outbox", "handover-*.json"))):
            h = try_load(p)
            if not isinstance(h, dict) or h.get("card") != "handover":
                continue
            to = (h.get("to") or {}).get("agent")
            arrived = []
            try:
                dst = member(to)
                arrived = [rel(ep, dst["path"]) for ep, e in envelopes(dst["path"], h.get("thread"))
                           if (e.get("payload") or {}).get("id") == h.get("id")]
            except Refused:
                pass
            waits = None
            if not arrived:
                try:
                    failed = rule_failures(h, member(to)["path"])
                except Refused as e:
                    failed = [str(e)]
                waits = ("the person's word for this crossing, the hub's rule not holding: %s" % "; ".join(failed)
                         if failed else "the hub's carry under its policy (handover with no --words)")
            out["handovers"].append({"card": rel(p), "from": m["agent"], "to": to, "thread": h.get("thread"),
                                     "crossed": arrived, "waits_for": waits})
    pol = try_load(policy_path()) or {}
    out["policy"] = {k: pol.get(k) for k in ("id", "list", "release", "ceiling_mode")}
    out["asks"] = [dict(try_load(p) or {}, file=rel(p)) for p in sorted(glob.glob(os.path.join(asks_dir(), "ask-*.json")))]
    out["stopped"] = [dict(q["stopped"], question=qid) for qid, (_, q) in sorted(questions().items())
                      if isinstance(q.get("stopped"), dict)]
    return out


# ---------------------------------------------------------------------------------------------------- main

def opt(rest, flag, required=True):
    if flag in rest:
        i = rest.index(flag)
        if i + 1 < len(rest):
            return rest[i + 1]
    if required:
        raise Refused("give %s" % flag)
    return None


def main(argv):
    cmds = ("members", "question", "agree", "tell", "go", "stop", "words", "round", "carry", "brief", "open", "wait",
            "collect", "handover", "release", "ceiling", "policy", "status")
    if not argv or argv[0] not in cmds:
        print(__doc__)
        return 1
    cmd, rest = argv[0], argv[1:]
    try:
        if cmd == "members":
            print(json.dumps({"hub": me(), "members": members_report()}, indent=2, ensure_ascii=False))
        elif cmd == "question":
            q, cards = question(opt(rest, "--draft"))
            print(json.dumps({"written": "question/%s.json" % q["id"], "question": q["question"],
                              "done_when": q["done_when"], "agreed": None,
                              "list": [{"id": c["id"], "to": c["to"]["agent"], "asks": c["asks"],
                                        "answers_items": c["answers_items"], "returns": c["returns"],
                                        "done_when": c["done_when"]} for c in cards]}, indent=2, ensure_ascii=False))
        elif cmd == "agree":
            p, q = agree(opt(rest, "--question"), opt(rest, "--words"))
            print(json.dumps({"written": rel(p), "agreed": q["agreed"]}, indent=2, ensure_ascii=False))
        elif cmd == "tell":
            p, record = tell(opt(rest, "--question"))
            print(json.dumps({"written": rel(p), "tell_the_person": record["list"], "told_at": record["told_at"],
                              "then": "go --question %s; the person can stop it (stop --words)" % record["question"]},
                             indent=2, ensure_ascii=False))
        elif cmd == "go":
            p, q = go(opt(rest, "--question"))
            print(json.dumps({"written": rel(p), "agreed": q["agreed"]}, indent=2, ensure_ascii=False))
        elif cmd == "stop":
            p, q = stop(opt(rest, "--question"), opt(rest, "--words"))
            print(json.dumps({"written": rel(p), "stopped": q["stopped"]}, indent=2, ensure_ascii=False))
        elif cmd == "ceiling":
            p, pol = ceiling(opt(rest, "--mode"), opt(rest, "--words"))
            print(json.dumps({"written": rel(p), "ceiling_mode": pol["ceiling_mode"]}, indent=2, ensure_ascii=False))
        elif cmd == "policy":
            print(json.dumps(policy(), indent=2, ensure_ascii=False))
        elif cmd == "words":
            p, q = words(opt(rest, "--question"), opt(rest, "--words"))
            print(json.dumps({"written": rel(p), "person_words": q["person_words"]}, indent=2, ensure_ascii=False))
        elif cmd == "round":
            quotes, i = [], 0
            while i < len(rest):
                if rest[i] == "--quote":
                    if i + 3 >= len(rest) + 0 and len(rest[i + 1:i + 4]) < 3:
                        raise Refused("--quote takes a question revision, an index and the words quoted")
                    quotes.append(tuple(rest[i + 1:i + 4]))
                    i += 4
                else:
                    i += 1
            p, card = next_round(opt(rest, "--assignment"), quotes, opt(rest, "--asks"))
            print(json.dumps({"written": rel(p), "card": card}, indent=2, ensure_ascii=False))
        elif cmd == "carry":
            print(json.dumps(carry(opt(rest, "--assignment"), opt(rest, "--session"), "--again" in rest), indent=2,
                             ensure_ascii=False))
        elif cmd == "brief":
            text, _ = brief(opt(rest, "--assignment"))
            print(text, end="")
        elif cmd == "open":
            print(json.dumps(open_session(opt(rest, "--assignment"), opt(rest, "--model"), opt(rest, "--effort"),
                                          opt(rest, "--permission-mode"), opt(rest, "--words", required=False)),
                             indent=2, ensure_ascii=False))
        elif cmd == "wait":
            s = opt(rest, "--slice", required=False)
            out, running = wait(float(s) if s else DEFAULT_SLICE)
            print(json.dumps({"sessions": out, "running": running}, indent=2, ensure_ascii=False))
            return 5 if running else 0
        elif cmd == "collect":
            print(json.dumps({"collected": collect(opt(rest, "--session"))}, indent=2, ensure_ascii=False))
        elif cmd == "handover":
            out = handover(opt(rest, "--card"), opt(rest, "--to"), opt(rest, "--session"),
                           opt(rest, "--words", required=False))
            print(json.dumps(out, indent=2, ensure_ascii=False))
            if out.get("held"):
                return 3
        elif cmd == "release":
            quotes, items, i = [], [], 0
            by_card = opt(rest, "--answered-by", required=False)
            card_quote = None
            while i < len(rest):
                if rest[i] == "--quote" and by_card is not None:
                    if i + 1 >= len(rest):
                        raise Refused("--quote takes the words of the card that answer the entry")
                    card_quote = rest[i + 1]
                    i += 2
                elif rest[i] == "--quote":
                    if len(rest[i + 1:i + 4]) < 3:
                        raise Refused("--quote takes a question revision, an index and the words quoted")
                    quotes.append(tuple(rest[i + 1:i + 4]))
                    i += 4
                elif rest[i] == "--item":
                    if i + 1 >= len(rest):
                        raise Refused("--item takes an item id")
                    items.append(rest[i + 1])
                    i += 2
                else:
                    i += 1
            p, record = release(opt(rest, "--result"), opt(rest, "--held"), quotes, items, by_card, card_quote)
            print(json.dumps({"written": rel(p), "release": record}, indent=2, ensure_ascii=False))
        else:
            print(json.dumps(status(), indent=2, ensure_ascii=False))
        return 0
    except Refused as e:
        print(json.dumps({"refused": str(e)}, indent=2, ensure_ascii=False))
        return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
