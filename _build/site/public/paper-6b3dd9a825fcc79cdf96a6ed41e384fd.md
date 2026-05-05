# Part-time Work and Productivity in Europe: Cross-Country Evidence

+++ {"part": "abstract"}

This project studies whether the claim that “less part-time work would raise
productivity” is supported by European data. I distinguish between the intensive margin
of labor supply, measured by usual weekly hours worked, and broader outcome measures
such as labour productivity per hour and GDP per capita. Using reproducible data
pipelines based on the Eurostat API, I construct a country-year panel for the EU27 from
2009 to 2024, together with a Germany snapshot for 2024 and an EU27 cross-section for
2024\.

The results show a clear negative relationship between the part-time share and usual
weekly hours, but no precise or robust evidence that a higher part-time share is
associated with lower labour productivity per hour. Overall, the findings suggest that
part-time work mainly changes the distribution of hours worked, while its link to
productivity is less straightforward than political debates often imply.

Note: {cite}`GaudeckerEconProjectTemplates` 's template is used to create this project.

+++

```{raw} latex
\clearpage
```

## Motivation

In recent political debates, part-time work is often discussed as if it automatically
decreases economic performance. This project takes a look at that statement. A reduction
in part-time work could increase hours per worker, but it does not automatically follow
that it would increase productivity per hour or overall output per person. Part-time
work might allow people to participate in the labor market that would otherwise not work
at all. To study this, I distinguish between the relationship between the part-time
share and average hours worked and part-time share and labour productivity per hour (or
GDP per capita).

A first motivation for this distinction is shown in {ref}`fig:de_snapshot_work_time`.
For Germany in 2024, part-time work varies strongly between genders, and only a
relatively small part of total employment consists of involuntary part-time work.

```{figure} public/snapshot_de_2024_work_time.png
---
width: 85%
label: fig:de_snapshot_work_time
---
Composition of employment in Germany in 2024: full-time, voluntary part-time, and involuntary part-time.
```

At the same time, {ref}`fig:de_snapshot_labor_status` shows that labor market status
differs not only in hours worked but also in whether people are employed at all. This
matters for the interpretation of part-time work: reducing part-time employment does not
automatically imply a move into full-time work, because part-time jobs may also support
labor market participation that would otherwise be lower. The relevant question is
therefore not only whether part-time work reduces hours per worker, but also whether it
is associated with broader outcomes such as inactivity, GDP per capita, and labor
productivity per hour.

```{figure} public/snapshot_de_2024_labor_status.png
---
width: 85%
label: fig:de_snapshot_labor_status
---
Composition of labor status in Germany in 2024: employed, unemployed, and inactive.
```

## Data

The analysis uses annual data from the {cite}`Eurostat2026`. The main labor-market
variables come from the EU Labour Force Survey and include the part-time share in
employment, involuntary part-time within part-time employment, the employment rate, and
unemployment measures. From these variables, I also construct inactivity as the residual
share of the population that is neither employed nor unemployed.

To study broader economic outcomes, I combine the labor-market panel with Eurostat data
on labour productivity per hour worked, GDP per capita in purchasing power standards
(PPS), and average usual weekly hours worked in the main job. The final dataset is a
country-year panel for the EU27 from 2009 to 2024. In addition, I use a Germany-specific
snapshot for 2024 and an EU27 cross-section for 2024.

## Part-time work and hours worked

The first question is whether a higher part-time share is mechanically associated with
lower hours worked. {ref}`fig:eu_pt_usual_hours` shows a clear negative relationship
between the part-time share and average usual weekly hours (main job) in the EU27 in
2024\. Countries with more part-time employment tend to have fewer usual hours **per
worker**. This result is not yet the same as saying that it lowers productivity per
hour.

```{figure} public/eu_pt_vs_usual_hours_2024.png
---
width: 85%
label: fig:eu_pt_usual_hours
---
Part-time employment and usual weekly hours across EU27 countries in 2024.
```

## Part-time work and productivity

The central claim of the project is addressed in {ref}`fig:eu_dpt_dprod`. The figure
relates the change in the part-time share between 2009 and 2024 to the change in labour
productivity per hour over the same period. The relationship is not strong or
systematic. Even countries with sizable increases in part-time work do not necessarily
show weaker productivity growth.

```{figure} public/eu_dpt_vs_dprod_2009_2024.png
---
width: 85%
label: fig:eu_dpt_dprod
---
Change in part-time employment and change in labour productivity per hour across EU countries, from 2009-2024.
```

This visual result is consistent with the panel regressions in {ref}`tab:summary`. I
estimate two-way fixed-effects models with country and year effects, using the part-time
share as the main regressor. The coefficient on the part-time share is clearly negative
for usual weekly hours, but much less informative for labour productivity per hour, GDP
per capita, and inactivity rate. In other words, the data support a strong association
between part-time work and hours worked, but not a straightforward claim that more
part-time work lowers productivity.

````{table} Estimation results of the linear regression (EU, 2009-2024).
---
label: tab:summary
align: center
---
```{include} tables/pt_estimation_results.md
```
````

Figure {ref}`fig:eu_2024_panel` complements the regression evidence by showing the 2024
EU cross-section for four outcomes. The clearest relationship is for usual weekly hours:
countries with a higher part-time share tend to report fewer hours worked per employee,
already shown above. This matches the regression results in {ref}`tab:summary`, where
the coefficient on the part-time share is clearly negative and precisely estimated. By
contrast, labour productivity per hour shows no equally strong pattern. Since this
measure captures output per hour worked rather than per worker, it is the most relevant
outcome for the claim that less part-time work would raise productivity, yet both the
figure and the table suggest that the relationship is weak. GDP per capita is a broader
measure of economic performance and likewise does not display a clear cross-sectional
gradient with respect to part-time employment. Finally, inactivity captures the
extensive margin of labor supply. Its inclusion matters because part-time work may
affect whether people work at all, not only how many hours they work. Here too, the
association is limited.

```{figure} public/eu_2024_panel.png
---
width: 95%
label: fig:eu_2024_panel
---
Part-time work and related outcomes across EU27 countries in 2024.
```

## Conclusion

This project shows that the relationship between part-time work and economic performance
is more complex than the political debate often suggests. Higher part-time employment is
clearly associated with fewer hours worked per employee, which is exactly what one would
expect. However, there is no equally clear evidence that a higher part-time share is
associated with lower labour productivity per hour. The main takeaway is that part-time
work should not be evaluated with only one outcome measure in mind. Hours per worker,
productivity per hour, and output per capita capture different dimensions of economic
performance, and they do not move one-for-one.

```{bibliography}
```
