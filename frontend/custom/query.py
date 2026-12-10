import re

import frontend.lib.utils as utils
from frontend.custom.config import ALLOWED_FILTERS


def get_obj_property(key, param):
    result = None
    if key in param:
        result = param[key]
    return result


def translate_params(**url_params):
    solr_delete = ["text", "keyword", "sectionType", "search-date-type"]
    solr_fields = [
        "_text_",
        "content_textual-content",
        "content_footnotes",
        "content_summary",
    ]

    # day and month are removed from the set_params array during date processing -- unless they are absolutely
    # necessary for weird impartial searches -- like searching for every letter written in a november.
    # This sort or search doesn't even work on the current site.
    remap_fields = ["day", "month", "dateRange"]
    solr_params = {}
    q = []
    fq = []
    filter = {}
    solr_name = ""

    set_params = {k: v for k, v in url_params.items() if v}

    if url_params.get("rows") is not None:
        solr_params["rows"] = url_params["rows"]
    set_params.pop("rows", None)

    # Tidy compound variable searches
    date_min = generate_datestring(
        get_obj_property("year", set_params),
        get_obj_property("month", set_params),
        get_obj_property("day", set_params),
    )
    date_max = generate_datestring(
        get_obj_property("year-max", set_params),
        get_obj_property("month-max", set_params),
        get_obj_property("day-max", set_params),
    )

    search_date_type = get_obj_property("search-date-type", set_params)

    if date_min or search_date_type == "between":
        for x in [
            "year",
            "month",
            "day",
            "year-max",
            "month-max",
            "day-max",
            "search-date-type",
        ]:
            set_params.pop(x, None)

        result = None
        predicate_type = "Within"
        if date_max or search_date_type == "between":
            date_max_final = date_max if date_max else "2009-02-12"
            date_min_final = date_min if date_min else "1609-02-12"
            predicate_type = "Intersects"
            result = f"[{date_min_final} TO {date_max_final}]"
        else:
            result = date_min
            if search_date_type in "after":
                predicate_type = "Intersects"
                result = f"[{date_min} TO 2009-02-12]"
            elif search_date_type == "before":
                predicate_type = "Intersects"
                result = f"[-3000-01-01 TO {date_min}]"
            else:
                result = date_min

        if result:
            fq.append(f"{{!field f=dateRange op={predicate_type}}}{result}")
    else:
        set_params.pop("search-date-type", None)
    # NB: Advanced search set f1-document-type=letter

    for name, value in set_params.items():
        if value:
            if name in remap_fields:
                val_string: str = utils.stringify(value)
                value_final = f"({val_string})"
                q.append(f"{name}:{value_final}")
            elif name in ["keyword", "text"]:
                val_string = utils.stringify(value)
                value_final = f"({val_string})"
                q.append(value_final)
            elif re.match(r"^f[0-9]+-date$", name):
                val_list = value
                val_list.sort()
                fields = ["facet-year", "facet-year-month", "facet-year-month-day"]
                for date in val_list:
                    date = re.sub(r'^"(.+?)"$', r"\1", date)
                    date_parts = date.split("::")
                    num_parts = len(date_parts)
                    if num_parts == 1:
                        solr_name = "facet-year"
                    elif num_parts == 2:
                        solr_name = "facet-year-month"
                    elif num_parts == 3:
                        solr_name = "facet-year-month-day"
                    for index, field in enumerate(fields):
                        if (num_parts - 1) <= index:
                            filter[f"f.{field}.facet.contains"] = re.sub(
                                r'^"(.+?)"$', r"\1", date
                            )
                        else:
                            d = "::".join(date_parts[: (index + 1)])
                            filter[f"f.{field}.facet.contains"] = re.sub(
                                r'^"(.+?)"$', r"\1", d
                            )
                    date_clean = re.sub(r'^"(.+?)"$', r"\1", date)
                    fq.append(f'{solr_name}:"{date_clean}"')
            elif name in ALLOWED_FILTERS:
                # match old-style xtf facet names f\d+-
                solr_name = re.sub(r"^f[0-9]+-(.+?)$", r"facet-\1", name)
                for x in utils.listify(value):
                    x_clean = re.sub(r'^"(.+?)"$', r"\1", x)
                    fq.append(f'{solr_name}:"{x_clean}"')
            elif re.match(r"^(facet|s)-.+?$", name):
                # Add facet params starting facet- or s- (only allowed on site)
                value_clean = re.sub(r'^"(.+?)"$', r"\1", value)
                fq.append(f'{name}:"{value_clean}"')
            elif name == "page":
                page = int(set_params["page"])
                start = (page - 1) * 20
                solr_params["start"] = start
            elif name == "sort":
                sort_raw = set_params["sort"]
                sort_val = sort_raw if sort_raw in ["title", "date"] else "score"
                sort_order = "desc" if sort_val == "score" else "asc"
                solr_params["sort"] = f"{sort_val} {sort_order}"
            elif name != "rows":
                val_string = utils.stringify(value)
                value_final = f"({val_string})"
                q.append(f"{name}:{value_final}")

    solr_params["fq"] = list(dict.fromkeys(fq))

    # Hack to ensure that empty q string or * returns all records
    # The whole code that generates the query string will need to be re-examined to deal with this better
    final_q = " ".join(q)
    if final_q in ["['*']", "['']"]:
        final_q = "*"
    solr_params["q"] = final_q
    if solr_params["q"] in ["['*']", "['']"]:
        solr_params["q"] = "*"
    solr_params = solr_params | filter
    for i in solr_delete + solr_fields:
        solr_params.pop(i, None)
    return solr_params


def generate_datestring(year, month, day):
    result = None
    if year:
        # If it's possible to create a valid dateRange token, do so and delete individual date params
        if not (day and not month):
            valid_tokens = [
                str(i).zfill(2) for i in [year, month, day] if i is not None
            ]
            start_date = "-".join(valid_tokens)
            result = start_date
        return result
