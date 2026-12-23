# Theory in brief

## Osmotic pressure

Reverse osmosis must overcome the osmotic pressure of the feed:

    pi = phi * i * C * R * T

For 35,000 mg/L seawater at 25 degC this is about 27 bar. As permeate is
withdrawn the remaining feed concentrates, so the membrane near the
brine end sees roughly twice the feed osmotic pressure at 45% recovery.
That is why seawater RO runs at 55-65 bar while brackish RO (3,000 mg/L,
pi about 2.3 bar) runs near 13 bar in this model.

## Solution-diffusion

Water and salt cross the membrane by different mechanisms:

    Jw = A * (dP - dPi)     water flux
    Js = B * (Cm - Cp)      salt flux
    Cp = Js / Jw            permeate concentration

Raising pressure increases water flux but barely changes salt flux, so
higher flux dilutes permeate salt. Warm feed raises both A and B, but B
rises faster - more water, poorer rejection. Fouling lowers A, so the
same flux needs more net driving pressure and more energy.

## Recovery and energy

Recovery `Y = Qp/Qf` trades intake/pretreatment size against osmotic
pressure: higher recovery means a more concentrated brine and higher
feed pressure. With a pressure exchanger recovering brine pressure
energy, SEC versus recovery is U-shaped in this model, with a shallow
minimum near 37% recovery for the baseline seawater case (2.53 kWh/m3)
rising to 2.67 kWh/m3 at 60% recovery. Without energy recovery the
baseline SEC jumps from 2.54 to 4.82 kWh/m3 - the single biggest lever
in the plant.

## Fouling and cleaning

Between cleanings the fouling factor decays exponentially; cleaning
restores most of it, with a small irreversible loss each cycle. Over
180 days with 45-day cleaning intervals the model SEC saw-tooths between
about 2.47 and 2.67 kWh/m3, quantifying what delayed cleaning costs.
