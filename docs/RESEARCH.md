# Research notes and sources

This simulator is an educational steady-state model. Parameter ranges and
validation bands were chosen from the desalination literature below; no
vendor-proprietary projection data is used.

## Model basis

- **Solution-diffusion transport** (`Jw = A*(dP - dPi)`, `Js = B*(Cm - Cp)`)
  is the standard RO membrane model originating with Lonsdale, Merten and
  Riley (1965) and used in every modern textbook treatment.
- **Osmotic pressure** via the van't Hoff relation with an osmotic
  coefficient: 35,000 mg/L seawater at 25 degC gives about 27 bar, the
  widely quoted textbook value; the brine at 45% recovery approaches
  50 bar, which is why seawater RO feed pressure sits at 55-65 bar.
- **Specific energy consumption**: modern seawater RO with isobaric
  energy recovery (pressure exchangers) operates around 2.5-4 kWh/m3 of
  permeate, down from roughly 5 kWh/m3 without energy recovery;
  brackish RO is typically well under 1.5 kWh/m3. These bands are the
  validation checks in `validation.py`.
- **Permeate quality**: single-pass seawater RO permeate is normally a
  few hundred mg/L TDS. 500 mg/L is the US EPA secondary drinking-water
  standard for TDS and a common palatability target; the WHO drinking
  water guidelines note palatability deteriorates markedly above
  1,000 mg/L.
- **Fouling** is represented by a permeability (fouling) factor that
  decays between cleanings and is mostly, not fully, restored by
  cleaning - the qualitative behaviour described in the fouling
  literature, simplified to an exponential decay.

## References

1. C. Fritzmann, J. Löwenberg, T. Wintgens, T. Melin, "State-of-the-art
   of reverse osmosis desalination", *Desalination* 216 (2007) 1-76.
   DOI: 10.1016/j.desal.2006.12.009
2. M. Elimelech, W. A. Phillip, "The Future of Seawater Desalination:
   Energy, Technology, and the Environment", *Science* 333 (2011)
   712-717. DOI: 10.1126/science.1200488
3. L. F. Greenlee, D. F. Lawler, B. D. Freeman, B. Marrot, P. Moulin,
   "Reverse osmosis desalination: Water sources, technology, and
   today's challenges", *Water Research* 43 (2009) 2317-2348.
   DOI: 10.1016/j.watres.2009.03.010
4. H. K. Lonsdale, U. Merten, R. L. Riley, "Transport properties of
   cellulose acetate osmotic membranes", *Journal of Applied Polymer
   Science* 9 (1965) 1341-1362. DOI: 10.1002/app.1965.070090413
5. R. L. Stover, "Seawater reverse osmosis with isobaric energy recovery
   devices", *Desalination* 203 (2007) 168-175.
   DOI: 10.1016/j.desal.2006.03.528
6. N. Voutchkov, *Desalination Engineering: Planning and Design*,
   McGraw-Hill, 2013. ISBN 978-0071777162
7. World Health Organization, *Guidelines for Drinking-Water Quality*,
   4th edition, 2017. https://www.who.int/publications/i/item/9789241549950
8. US EPA, Secondary Drinking Water Standards (TDS 500 mg/L).
   https://www.epa.gov/dwstandardsregulations/secondary-drinking-water-standards-guidance-nuisance-chemicals
