from kleidung import *
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def streifen(t): # gestreiftes Hemd: heller Grundstoff, Streifen nur noch in der Farbzone
    def g(c): a, n = t(c); c['alt'] = a.copy(); l = weich(fuellen(a, c['mk']), 14) @ L3; return np.repeat((.8 + 0 * l)[:, :, None], 3, 2).astype(np.float32), n
    return g
def zstreifen(c, a): q = fuellen(c['alt'], c['mk']); d = (q @ L3).astype(np.float32); m = weich(d, 7); return 1 - ss(.0, .09, d - m - .02) if False else np.clip(1 - ss(.16, .34, d), 0, 1).astype(np.float32)
def ruhig(t, teile, ton=.8): # Hemd unter der Jacke: einfarbig, nur Falten bleiben
    def g(c): a, n = t(c); w = np.isin(c['m']['tz'][np.maximum(c['ti'], 0)], teile); a = a.copy(); a[w] = ton; return a, n
    return g
def zschuh(sohle=None): # Strumpf = Zweitfarbe, Sohle auf Wunsch Originalbild
    def z(c, a):
        r = np.where(istsocke(c), 0., 1.).astype(np.float32)
        if sohle is not None: r[(c['N'][:, :, 1] < -.55) & (r > .5)] = sohle
        return r
    return z
def muster(art, f=1.): # eigene Stoffmuster, im Raum aufgetragen: uni, punkte, blüten (Zweitfarbe in der Farbzone)
    def g(c):
        a = np.full(c['ti'].shape + (3,), .84, np.float32); n = np.dstack([np.zeros(c['ti'].shape + (2,)), np.ones(c['ti'].shape)]).astype(np.float32); P, N = c['P'], c['N']; zo = np.ones(c['ti'].shape, np.float32); c['zo'] = zo
        if art == 'uni': return a, n
        w = np.arctan2(P[:, :, 0], P[:, :, 2] + .2) * 1.55; h = P[:, :, 1]; q = np.where(np.abs(N[:, :, 1]) > .8, P[:, :, 0], w); u, v = q * 2.6 * f, h * 2.6 * f; r = np.random.default_rng(3); Z = r.random((64, 64, 4)); d = np.zeros(c['ti'].shape, np.float32)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                iu, iv = np.floor(u).astype(int) + dx, np.floor(v).astype(int) + dy; z = Z[iv % 64, iu % 64]; x, y = u - iu - .5 - (z[:, :, 0] - .5) * .5, v - iv - .5 - (z[:, :, 1] - .5) * .5; R = np.hypot(x, y); t = np.arctan2(y, x) + z[:, :, 2] * 6.28; k = .17 + .13 * z[:, :, 3]
                if art == 'punkte': d = np.maximum(d, 1 - ss(.15, .19, np.hypot(u - iu - .5, v - iv - .5)))
                else: blatt = k * (.62 + .38 * np.abs(np.cos(2.5 * t))); d = np.maximum(d, (1 - ss(blatt - .03, blatt + .03, R)) * np.where(R < k * .24, .35, 1)); x2, y2 = x - .27 * np.cos(z[:, :, 2] * 9), y - .27 * np.sin(z[:, :, 2] * 9); e = np.hypot(x2 * np.cos(t * 0 + z[:, :, 2] * 5) + y2 * np.sin(z[:, :, 2] * 5), (-x2 * np.sin(z[:, :, 2] * 5) + y2 * np.cos(z[:, :, 2] * 5)) * 2.6); d = np.maximum(d, .55 * (1 - ss(.1, .14, e)))
        c['zo'] = 1 - d; return a, n
    return g
def NORMAL(n): return n + '_normal.jpg' if os.path.exists(TEX + n + '_normal.jpg') else None
KNIE = gelenke(VB[0])['lowerleg01.L____head'][1]
def alle():
    S = {}
    S['tee'] = lambda: fertig('tee', garnitur('outfit_male_casualsuit06', 1, [0]), eben(.86, 'outfit_male_casualsuit06_normal.jpg'))
    S['tee_w'] = lambda: fertig('tee_w', brustglatt(garnitur('outfit_female_casualsuit01', 0, [0])), eben(.86, 'outfit_female_casualsuit01_normal.jpg'))
    S['langarm'] = lambda: fertig('langarm', garnitur('outfit_male_casualsuit02', 1, [1]), eben(.86, 'outfit_male_casualsuit02_normal.jpg'))
    S['hemd'] = lambda: fertig('hemd', garnitur('outfit_male_casualsuit03', 1, [0]), streifen(quelle('outfit_male_casualsuit03.jpg', 'outfit_male_casualsuit03_normal.jpg')), zone=zstreifen)
    S['bluse'] = lambda: fertig('bluse', brustglatt(garnitur('outfit_female_elegantsuit01', 0, [1])), streifen(quelle('outfit_female_elegantsuit01.jpg', 'outfit_female_elegantsuit01_normal.jpg')), zone=zstreifen)
    S['feldjacke'] = lambda: fertig('feldjacke', garnitur('outfit_male_casualsuit05', 1, [0, 1, 2]), ruhig(quelle('outfit_male_casualsuit05.jpg', 'outfit_male_casualsuit05_normal.jpg'), [0, 2]), (5200, 1300, 360, 120), zone=teilzone([1], [0, 2]))
    S['sakko'] = lambda: fertig('sakko', garnitur('outfit_male_elegantsuit01', 1, [1]), hemdteile(quelle('outfit_male_elegantsuit01.jpg', None, aus_bild=2.5)), (6500, 1500, 380, 120), zone=lambda c, a: c['zo'], ao_min=lambda X: .98 * np.clip((X[:, 1] - 5.5) / .3, 0, 1) * (np.abs(X[:, 0]) < .85) * np.clip((X[:, 2] - .2) / .3, 0, 1))
    S['zweireiher'] = lambda: fertig('zweireiher', garnitur('outfit_toigo_male_double-breasted_suit', 1, [i for i in range(17) if i != 0]), quelle('outfit_toigo_male_double-breasted_suit.jpg', 'outfit_toigo_male_double-breasted_suit_normal.jpg'), (5200, 1300, 360, 120), zone=teilzone([i for i in range(17) if i not in (12, 13, 14)], [13, 14]))
    S['blazer'] = lambda: fertig('blazer', brustglatt(garnitur('outfit_toigo_female_suit', 0, [2, 5])), quelle('outfit_toigo_female_suit.png', None, aus_bild=2.0), (9500, 2000, 420, 130), ohne_saum=True, zone=teilzone([5], [2]))
    S['latzhose'] = lambda: fertig('latzhose', garnitur('outfit_male_worksuit01', 1), quelle('outfit_male_worksuit01.jpg', 'outfit_male_worksuit01_normal.jpg'), (6000, 1500, 420, 140), zone=bildzone(lambda a, c: np.where(a[:, :, 2] - a[:, :, 0] > .12, 1, np.where(a.min(2) > .85, 0, .5))))
    S['jeans'] = lambda: fertig('jeans', garnitur('outfit_male_casualsuit02', 1, [0]), quelle('outfit_male_casualsuit02.jpg', 'outfit_male_casualsuit02_normal.jpg'), (1700, 700, 240, 80))
    S['jeans_eng'] = lambda: fertig('jeans_eng', garnitur('outfit_female_casualsuit01', 0, [1]), quelle('outfit_female_casualsuit01.jpg', 'outfit_female_casualsuit01_normal.jpg'), (1700, 700, 240, 80))
    S['shorts_jeans'] = lambda: fertig('shorts_jeans', garnitur('outfit_female_casualsuit02', 0, [0, 1]), quelle('outfit_female_casualsuit02.jpg', 'outfit_female_casualsuit02_normal.jpg'), (2400, 700, 200, 60), zone=bildzone(lambda a, c: np.where(weich(a[:, :, 0] - a[:, :, 2], 2) > .05, .5, 1)))
    S['anzughose'] = lambda: fertig('anzughose', garnitur('outfit_male_elegantsuit01', 1, [0]), quelle('outfit_male_elegantsuit01.jpg', None, aus_bild=2.0), (2600, 800, 240, 80))
    S['rock'] = lambda: fertig('rock', garnitur('outfit_female_elegantsuit01', 0, [0]), quelle('outfit_female_elegantsuit01.jpg', 'outfit_female_elegantsuit01_normal.jpg'), (900, 400, 160, 60), weit=3.0, rock=.7)
    S['leggings'] = lambda: fertig('leggings', garnitur('outfit_female_sportsuit01', 0, [1]), eben(.86, None), (1700, 700, 240, 80))
    S['kleid_midi'] = lambda: fertig('kleid_midi', brustglatt(garnitur('outfit_toigo_halter_dress_midi', 0)), muster('bluten'), (4200, 1100, 320, 110), weit=3.4, rock=1.2, zone=lambda c, a: (np.savez(AUS + 'dbg.npz', a=a, zo=c['zo'], og=c['or'], I=inseln(c), P=c['P'], ti=c['ti'], mk=c['mk'], U=c['U']), c['zo'])[1])
    S['kleid_stufen'] = lambda: fertig('kleid_stufen', brustglatt(garnitur('outfit_toigo_dress_with_tiered_skirt', 0)), quelle('outfit_toigo_dress_with_tiered_skirt.jpg', None, aus_bild=1.5), (6500, 1500, 400, 120), weit=3.4, rock=1.2, zone=bildzone(lambda a, c: np.where(weich(np.abs(a - np.array([.93, .74, .78])).max(2).astype(np.float32), 5) < .09, 1, .5)))
    S['kleid_glocke'] = lambda: fertig('kleid_glocke', brustglatt(ab(garnitur('outfit_toigo_halter_dress_with_fluted_skirt', 0), lambda p: p[:, 1] - KNIE - .25)), muster('uni'), (5200, 1300, 360, 120), weit=3.4, rock=1.2, zone=bildzone(lambda a, c: 1 - .0 * a[:, :, 0]))
    S['tunika'] = lambda: fertig('tunika', garnitur('outfit_wdg_mycenaean_tunic', 0), quelle('outfit_wdg_mycenaean_tunic.jpg'), (2600, 900, 260, 90), weit=3.4, zone=bildzone(lambda a, c: ss(.45, .6, a @ L3)))
    for i, n in enumerate(['schuh_leder', 'schuh_wander', 'schuh_fein', 'schuh_schwarz']):
        k = i + 1; S[n] = (lambda k, n: lambda: fertig(n, garnitur(f'shoes_shoes0{k}', 1), socke(quelle(f'outfit_shoes0{k}.jpg', f'outfit_shoes0{k}_normal.jpg' if k in (1, 4) else None, aus_bild=0 if k in (1, 4) else 2.0)), (3000, 700, 160, 50), art='schuh', ohne_saum=True, res=512, zone=zschuh(.5 if n == 'schuh_wander' else None)))(k, n)
    return S
if __name__ == '__main__':
    S = alle(); w = sys.argv[1:] or list(S); koerperdaten()
    for k in w: S[k]()
