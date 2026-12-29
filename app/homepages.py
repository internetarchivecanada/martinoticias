"""The saved home pages shown in the gallery. No dependencies, so tools can import it."""
# One saved copy of the home page from each year, from the Wayback Machine's index.
HOME = ["20020526173627", "20030607194128", "20040707084411", "20050701080520", "20060702181103",
        "20070710193948", "20080701041948", "20090701175545", "20100701115048", "20110105031635",
        "20120605000836", "20130707101401", "20140611192335", "20150707072840", "20160702100008",
        "20170701213839", "20180701033134", "20190602033503", "20200601003020", "20210601142746",
        "20220601002506", "20230701073930", "20240701020951", "20250701004135", "20260707165844"]


def home_url(ts):
    # From late 2018 to 2023 the home page was at the Radio Televisión Martí address.
    host = "https://www.radiotelevisionmarti.com/" if "2019" <= ts[:4] <= "2022" else "http://www.martinoticias.com/"
    return "https://web.archive.org/web/%s/%s" % (ts, host)
