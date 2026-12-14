from measure import scan
def regions(t):
    yield (1510,645,1920,1080), lambda m: m['w']>70 and m['y']>700
    yield (0,0,1920,1080), lambda m: m['w']>195
scan('work/V8bwQmNM1Y8.mp4','work/track.csv',5,regions)
