from dataclasses import dataclass
from html import escape

import plotly.graph_objects as go

from ..models import GameResult
from ..score_categories import SCORE_CATEGORIES, ScoreCategory
from .chart_style import (
    OVERALL_SCORE_ONLY_COLOR,
    SCORE_CATEGORY_COLORS,
    apply_common_chart_layout,
)


@dataclass(frozen=True)
class GameScoreRow:
    result: GameResult
    category_points: dict[ScoreCategory, int]


def build_game_score_rows(results) -> list[GameScoreRow]:
    return [
        GameScoreRow(
            result=result,
            category_points={
                category: points
                for category in SCORE_CATEGORIES.values()
                if (points := getattr(result, category.field_name)) is not None
            },
        )
        for result in results
    ]


def build_game_score_breakdown_chart(rows: list[GameScoreRow]) -> go.Figure:
    figure = go.Figure()
    result_ids = [str(row.result.pk) for row in rows]
    participant_names = [escape(row.result.participant.name) for row in rows]
    scores = [row.result.score for row in rows]
    has_total_only = any(not row.category_points for row in rows)

    if any(row.category_points for row in rows):
        for key, category in SCORE_CATEGORIES.items():
            points = [row.category_points.get(category) for row in rows]
            figure.add_bar(
                x=points,
                y=result_ids,
                orientation="h",
                name=category.label,
                marker_color=SCORE_CATEGORY_COLORS[key],
                text=[str(value) if value else "" for value in points],
                textposition="inside",
                insidetextanchor="middle",
                insidetextfont={"color": "#212529", "size": 12},
                textangle=0,
                customdata=participant_names,
                hovertemplate=f"%{{customdata}}<br>{category.label}: %{{x}} points<extra></extra>",
            )

    if has_total_only:
        figure.add_bar(
            x=[row.result.score if not row.category_points else None for row in rows],
            y=result_ids,
            orientation="h",
            name="Overall score only",
            marker_color=OVERALL_SCORE_ONLY_COLOR,
            customdata=participant_names,
            hovertemplate="%{customdata}<br>Overall score only: %{x} points<extra></extra>",
        )

    figure.add_scatter(
        x=scores,
        y=result_ids,
        mode="text",
        text=[str(score) for score in scores],
        textposition="middle right",
        cliponaxis=False,
        hoverinfo="skip",
        showlegend=False,
    )

    apply_common_chart_layout(figure=figure)
    figure.update_layout(
        barmode="stack",
        uniformtext_minsize=12,
        uniformtext_mode="hide",
        bargap=0.35,
        height=max(340, 65 * len(rows) + 150),
        margin={"l": 12, "r": 32, "t": 12, "b": 36},
        legend={
            "y": -0.22,
            "yanchor": "top",
            "itemclick": False,
            "itemdoubleclick": False,
        },
        showlegend=True,
    )
    maximum_score = max(scores, default=0)
    figure.update_xaxes(
        title_text="Points",
        range=[0, maximum_score + max(5, maximum_score * 0.12)],
        fixedrange=True,
    )
    figure.update_yaxes(
        type="category",
        categoryorder="array",
        categoryarray=result_ids,
        autorange="reversed",
        tickmode="array",
        tickvals=result_ids,
        ticktext=participant_names,
        automargin=True,
        fixedrange=True,
    )
    return figure
