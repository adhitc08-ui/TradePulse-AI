"""Masks are drawn in the original illustration's 1942 x 809 coordinate space."""
import base64
from pathlib import Path

import streamlit as st


def outline(points):
    return ", ".join(f"{x/19.42:.3f}% {y/8.09:.3f}%" for x, y in points)


BULL = [(0,157),(40,150),(80,137),(138,134),(210,164),(269,145),(332,146),(402,179),
        (454,205),(501,193),(543,195),(632,213),(672,210),(709,197),(749,162),
        (741,187),(715,213),(679,236),(630,249),(572,250),(602,268),(625,282),
        (699,301),(745,297),(778,278),(796,252),(798,221),(806,244),(799,277),
        (775,310),(738,333),(693,344),(651,343),(677,394),(670,411),(696,454),
        (723,485),(734,510),(721,526),(718,541),(690,568),(660,562),(623,572),
        (598,551),(541,538),(502,550),(476,544),(461,527),(427,521),(389,533),
        (437,559),(478,602),(502,642),(561,680),(655,809),(0,809)]
BEAR = [(1942,112),(1873,112),(1820,115),(1759,134),(1711,172),(1691,149),
        (1651,148),(1618,171),(1597,202),(1543,220),(1526,200),(1497,204),
        (1470,237),(1475,251),(1422,284),(1373,341),(1309,363),(1299,384),
        (1321,426),(1345,438),(1366,464),(1359,440),(1381,448),(1407,468),
        (1427,510),(1421,538),(1399,526),(1414,556),(1416,578),(1458,588),
        (1511,559),(1594,539),(1542,598),(1488,683),(1441,707),(1413,768),
        (1372,809),(1942,809)]
COIN = [(907,518),(916,485),(939,446),(965,415),(1000,386),(1035,369),
        (1066,365),(1087,370),(1108,390),(1120,418),(1118,451),(1106,488),
        (1082,529),(1051,564),(1018,590),(982,605),(955,606),(930,592),
        (915,576),(906,550)]


@st.cache_data
def scene():
    def asset(name):
        return base64.b64encode(Path(__file__).with_name(name).read_bytes()).decode("ascii")

    return f"""<style>.print > .bull,.print > .bear,.print > .coin {{ background-image:url(data:image/png;base64,{asset('market.png')}) }}</style>
<div class="reel">
<div class="stage">
<div class="cover">
<div class="title"><em>The</em><h1>TradePulse</h1></div>
<a href="#analyze" target="_self" class="scene" aria-label="Skip to the market charts">
<div class="print">
<div class="skyline" style="background-image:url(data:image/png;base64,{asset('skyline.png')})"></div>
<div class="bull" style="clip-path:polygon({outline(BULL)})"></div>
<div class="bear" style="clip-path:polygon({outline(BEAR)})"></div>
<div class="coin" style="clip-path:polygon({outline(COIN)})"></div>
</div>
</a>
</div>
<div class="folio"><small>01 / Market edition</small><a href="#analyze" target="_self">Follow the markets ↓</a></div>
</div>
</div>"""
