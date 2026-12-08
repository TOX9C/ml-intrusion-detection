# Lesson 1 — Networks and attacks

**Goal:** understand what our data actually describes. No machine learning yet.

---

## 1.1 How computers talk: packets

When your phone loads a web page, it doesn't send one big message. It sends many small pieces called
**packets**. Think of a packet as an envelope:

- **On the outside (the header):** who sent it, who it's going to, which "language" it uses, and a few
  control numbers.
- **Inside (the payload):** the actual content, such as a piece of the web page.

A single page load can be dozens or hundreds of packets going back and forth.

## 1.2 A conversation: the flow

All the packets between the same two machines, for the same purpose, at the same time, form one
**conversation**. In network security this is called a **flow** (or connection).

> Example: your laptop asking a server for `google.com` and the server answering is one flow.

**Our dataset never contains raw packets. Each row is one flow, already summarized as numbers.** A program
(Argus and Bro/Zeek, in our dataset's case) watched the packets and wrote down things like:

| What was measured | Column name | Example |
|---|---|---|
| How long the conversation lasted | `dur` | 0.12 seconds |
| Packets sent by each side | `spkts`, `dpkts` | 6 and 4 |
| Bytes sent by each side | `sbytes`, `dbytes` | 258 and 172 |
| Which transport "language" | `proto` | tcp |
| Which application | `service` | http, dns, ftp, none ... |
| How the conversation ended | `state` | FIN, CON, INT, REQ |

`s` at the start of a name means **source** (the side that started the conversation). `d` means
**destination** (the side that answered).

## 1.3 Three words you'll see constantly

- **Protocol (`proto`).** The rules for how packets travel.
  - **TCP** is like a phone call: both sides say hello first (the "handshake"), lost pieces are re-sent,
    and the call ends with goodbye.
  - **UDP** is like throwing postcards: no hello, no guarantee they arrive. Fast, used by DNS and video.
- **Service (`service`).** What the conversation is *for*: `http` (web), `dns` (looking up names),
  `ftp` (file transfer), `smtp` (email), `ssh` (remote login). `none` means the tool couldn't tell.
- **State (`state`).** Roughly, how the conversation ended. `FIN` means it finished normally. `CON` means
  it was still connected. `INT` means there was no proper two-way conversation (common for UDP and for
  one-sided traffic). `REQ` means a request with no answer.

**TTL (time to live)** gets its own mention because it matters later (Lesson 4). Every packet carries a
counter that drops by 1 each time it passes a router, so that lost packets don't circle forever. The
starting value depends on the sender's operating system. Columns `sttl` and `dttl` record it for each side.

## 1.4 What an "intrusion" is

An **intrusion** is any attempt to use, damage or spy on a computer system without permission. An
**Intrusion Detection System (IDS)** watches the network and raises an alarm when traffic looks like an
attack.

> **IDS vs firewall:** a firewall is the door lock (it blocks by rule). An IDS is the security camera
> (it watches and alerts).

There are two classic ways to build an IDS:

| Approach | How it works | Weakness |
|---|---|---|
| **Signature-based** | A list of hand-written rules: "if you see X, alert" | Attackers change X slightly and the rule misses it |
| **Anomaly-based** | Learn what normal looks like, alert on anything unusual | Many false alarms, because unusual isn't always bad |

**Our project:** use machine learning to *learn* what each attack looks like from labeled examples.
It's more flexible than hand-written rules because it learns patterns, not exact strings.

## 1.5 The 9 attack families in our data

| Family | Plain English | Real-world picture |
|---|---|---|
| **Reconnaissance** | Scanning and probing, the "casing the building" phase | Checking which doors and windows exist |
| **Analysis** | Port scans, spam and HTML file penetration | Another kind of probing; overlaps a lot with others |
| **Fuzzers** | Sending random or garbage input to crash a program | Shaking a vending machine to see what falls out |
| **DoS** (Denial of Service) | Overwhelming a service so real users can't use it | 1,000 people blocking a shop entrance |
| **Exploits** | Taking advantage of a known software bug | Using a known broken lock |
| **Backdoor** | Bypassing authentication to get hidden access | A secret door the attacker installed |
| **Shellcode** | Small pieces of code that take control of a machine | The tool used once inside |
| **Worms** | Malware that copies itself to other machines | A disease that spreads by itself |
| **Generic** | Attacks against encryption that work on any block cipher | Trying a method that breaks many safes |

Plus **Normal**: everyday, harmless traffic.

> **Why this matters later:** some of these families describe *different stages of the same attack*
> (probe, then break in, then take control). So their flows can look almost identical, and no model can
> perfectly tell them apart. This explains a lot of our results in Lesson 7.

---

## Check yourself

1. What's the difference between a packet and a flow?
2. What do the `s` and `d` at the start of column names mean?
3. Why would a signature-based IDS miss a slightly changed attack?
4. Name two attack families that could easily look alike, and say why.

---

## Questions & answers

> Add questions at the bottom. Format: **Q (date, name):** ... then **A:** ...

**Q (2026-11-27, Claude, an expected question):** If the data is just numbers, how can it tell an attack
apart? There's no content to read.
**A:** Attacks have a different *shape*. A port scan is thousands of tiny, short flows to many ports. DoS
is huge numbers of packets in a short time. A normal web visit is a few packets with a medium amount of
bytes coming back. The model learns these shapes from the numbers.
