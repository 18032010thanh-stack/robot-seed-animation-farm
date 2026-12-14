# R17 native light-transport diagnosis — read only

The saved R17 scene was inspected without rebuild, modification, saving or rendering. Its source SHA256 remains `5d0ea99bf6fc63679f2816b23afa43e7486303201758b623d83aa099c51ac2a8`; scene SHA256 remains `1a7489b5fdb0747f87ebd34df0d80c5df044de39df04119cd7d58a236414db71`.

## Finding

**The missing console highlights come from the frozen incoming light geometry, not insufficient gain or a detached receiver.** The actual receiving supports are correctly located and oriented. The current rays miss the authored apertures inY and, independently, hit intervening furniture too low. Merely widening apertures would retain these shadows.

| Receiver | Existing-ray crossing of windowY | Authored apertures | Native support distance |
|---|---|---|---|
|Near console apron|6.870–8.257|First interval starts9.74.|0.000500m|
|Far console apron|8.339–9.725|First interval starts9.74.|0.000500m|
|Foreground left top|-0.484–3.745|First interval starts9.74.|0.000300m|
|Foreground right top|0.693–4.566|First interval starts9.74.|0.000300m|

Each receiver was sampled at465 interior points. All were rejected before the first authored aperture inY. All tested supports face the light. These distances verify geometric placement only; they are not likeness scores.

## Independent obstruction

For the source330 bright console-triangle observation(1600,795), the existing support point is approximately(7.019,1.082,-3.864). Its frozen ray reaches window(0.16,7.093,-3.375), outside the authored openings. Without that aperture gate it hits the central desk divider at approximately(4.243,3.514,-3.666),3.69m from the receiving point. This is a real intervening surface, not numerical self-shadowing.

For source332 bright apron observations, the same low direction hits the central bank’s right apron aroundx5.043,z-3.83. Near chairs also block substantial portions of each console. Removing correct desks/chairs or increasing transparency merely to bypass this would change the source room.

## Existing apertures can reach the console from other directions

A separate read-only test sampled252 points in the unchanged apertures, casting receiver-to-window rays and retaining the real room geometry. It did not choose or fit a new light origin. The source330 bright-triangle point has78 clear directions; source332 central bright apron has71; its broader left highlight has26. Clear directions principally enter higher in the current windows, roughlyz=-2.27 to-1.13 rather than the frozen ray’sz≈-3.4.

Thus useful receiving geometry and open paths already exist. The single exterior origin(-10,16,-2.65) selects an unsuitable direction/height for those source highlights. Actual R17 images should guide a constrained source-event angular/height treatment before any change; these per-point feasibility rays are not a jointly fitted emitter or visual result.

## Foreground light has separate ownership

The warm circular spots at source330/332 lie beside the desk lamp. They are local lamp pools and should not be forced into window-aperture transport. R17 already models their worktop support separately; actual imagery must verify the result.

The sampled broad cool foreground-top point has zero clear rays out of252 through these particular apertures because the foreground backboard blocks them. Overhead/ambient source contribution must remain a separate issue. The diagnostic does not justify deleting its backboard or treating the local warm lamp circle as evidence for another window light.

## Frozen state

No origin, aperture, receiver, pigment gain, camera, actor or runtime source changed. No additional build or local render occurred. G1/G2/G3 remain false. The companion JSON contains exact support observations, ray hits, aperture tests, obstruction names and sampled feasibility counts.
