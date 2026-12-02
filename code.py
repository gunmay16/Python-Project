# MessMate - Mess Feedback Analyzer
import time
ML = ["breakfast", "lunch", "dinner"]       # valid meals
ST = ["1", "2", "3", "4", "5"]              # valid ratings

class MessMate:
    def __init__(self, fn, rf):
        self.fn, self.rf, self.data, self.rv = fn, rf, [], []
        open(rf, "a").close()               # make reviews file if missing

    def rd(self, fn):                       # file -> list of lines
        f = open(fn)
        L = f.read().rstrip("\n").split("\n")
        f.close()
        return L
    def wr(self, fn, L):                    # list of lines -> file
        f = open(fn, "w")
        f.write("\n".join(L) + "\n")
        f.close()
    def rep(self, fn, old, new):            # replace one line of a file
        L = self.rd(fn)
        if old in L: L[L.index(old)] = new
        self.wr(fn, L)

    def ok_date(self, D):
        return len(D) == 10 and D[4] + D[7] == "--" and D.replace("-", "").isdigit() and 1 <= int(D[5:7]) <= 12 and 1 <= int(D[8:]) <= 31

    def load(self):
        self.data, self.rv = [], []
        for l in self.rd(self.fn)[1:]:
            P = l.strip().split(",")
            if len(P) == 4 and self.ok_date(P[0]) and P[1] in ML and P[2] != "" and P[3] in ST:
                self.data.append((P[0], P[1], P[2], int(P[3])))
        self.data.sort()                    # oldest first
        for l in self.rd(self.rf):
            if len(l.strip().split("|")) == 6:
                self.rv.append(l.strip().split("|"))

    def avg(self, K, i):                    # (average, count) of rows whose column i is K
        L = []
        for d in self.data:
            if d[i].lower() == K.lower():
                L.append(d[3])
        if len(L) == 0: return 0, 0
        return sum(L) / len(L), len(L)

    def analyse(self):
        G, T = {}, []
        for d in self.data:
            if d[2] not in G: G[d[2]] = []
            G[d[2]].append(d[3])
        for F in G:
            L = G[F]
            if len(L) < 3: continue         # too few ratings
            h = len(L) // 2
            ch = sum(L[h:]) / (len(L) - h) - sum(L[:h]) / h     # newer - older
            S, tr, w, ad = round(sum(L) / len(L), 2), "stable", "", "KEEP"
            if ch >= 0.5: tr = "improving"
            elif ch <= -0.5: tr, w = "declining", " (warning: check recent quality)"
            if S < 2.5: ad = "REPLACE"
            elif S < 3.5: ad = "IMPROVE"
            T.append((S, F, tr + " -> " + ad + w))
        T.sort(reverse=True)                # best score first
        return T

    def report(self):
        T = self.analyse()
        if len(T) == 0: return "Not enough data."
        L = ["RANKING"]
        for i in range(len(T)):
            L.append(f"{i + 1}. {T[i][1]:<14}{T[i][0]:<5}{'#' * round(T[i][0] * 4)}  {T[i][2]}")
        L.append("\nMEAL AVERAGES")
        for M in ML:
            S, C = self.avg(M, 1)
            if C > 0: L.append(M.capitalize() + ": " + f"{S:.2f}")
        L.append("\nBest dish: " + T[0][1] + "   Worst dish: " + T[-1][1])
        return "\n".join(L)

    def lookup(self):
        while True:
            F = input("Dish name (or 'quit' to go back): ").strip()
            if F.lower() == "quit": break
            S, C = self.avg(F, 2)
            if C == 0: print("Dish not found in the menu. Try again.")
            else: print(F.capitalize() + ":", round(S, 1), "out of 5 (" + str(C) + " ratings)")

    def ask(self, txt, opts):               # keep asking until the answer is in opts
        while True:
            x = input(txt).strip().lower()
            if x in opts: return x
            print("Choose from:", ", ".join(opts))

    def view_rev(self):
        F = input("Dish name (press Enter to see all): ").strip().lower()
        C = 0
        for p in self.rv:
            if F == "" or p[2].lower() == F:
                print(p[0], "|", p[2], "(" + p[1] + ") |", p[3] + "/5 |", p[4] + ":", p[5])
                C += 1
        if C == 0: print("No reviews found.")

    def add_rev(self):
        F = ""
        while F == "":
            F = input("Dish name: ").strip().replace(",", "").replace("|", "").title()
        M = self.ask("Meal (breakfast/lunch/dinner): ", ML)
        R = self.ask("Rating (1-5): ", ST)
        N = input("Your name: ").strip().replace("|", "") or "Anonymous"
        C = input("Your review: ").strip().replace("|", "/") or "No comment"
        D = time.strftime("%Y-%m-%d")
        self.wr(self.rf, self.rd(self.rf) + ["|".join([D, M, F, R, N, C])])
        self.wr(self.fn, self.rd(self.fn) + [",".join([D, M, F, R])])   # counts in averages
        self.load()
        print("Review added!", F, "is now", round(self.avg(F, 2)[0], 1), "out of 5")

    def update_rev(self):
        N = input("Your name: ").strip().lower()
        F = input("Dish name: ").strip().lower()
        p = []
        for q in self.rv:
            if q[4].lower() == N and q[2].lower() == F:
                p = q                       # last matching review
        if p == []:
            print("No review found for that name and dish.")
            return
        R = self.ask("New rating (1-5): ", ST)
        C = input("New review (press Enter to keep old): ").strip().replace("|", "/") or p[5]
        self.rep(self.fn, ",".join(p[:4]), ",".join(p[:3]) + "," + R)
        self.rep(self.rf, "|".join(p), "|".join(p[:3] + [R, p[4], C]))
        self.load()
        print("Review updated!", F.title(), "is now", round(self.avg(F, 2)[0], 1), "out of 5")

    def run(self):
        while True:
            print("\n===== MESSMATE =====\n1. Look up a dish rating\n2. Ranking + meal averages\n3. Save report to file\n4. View reviews\n5. Add your review\n6. Update your review\n7. Quit")
            c = input("Choose 1-7: ").strip()
            if c == "1": self.lookup()
            elif c == "2": print("\n" + self.report())
            elif c == "3": self.wr("analysis_report.txt", [self.report()]); print("Report saved to analysis_report.txt")
            elif c == "4": self.view_rev()
            elif c == "5": self.add_rev()
            elif c == "6": self.update_rev()
            elif c == "7": break
            else: print("Please enter a number from 1 to 7.")
        print("Thank you for using MessMate!")

A = MessMate("feedback.csv", "reviews.txt")
A.load()
A.run()